import json, math, datetime, urllib.request, urllib.parse, time, sys, os
sys.path.insert(0,"/home/user/kalpesh00917")
import nse_wr_macd as w
IST=w.IST
def get(sym):
    f="idx_%s.json"%sym.strip("^")   # local cache of Yahoo daily data
    if os.path.exists(f): return json.load(open(f))
    url="https://query2.finance.yahoo.com/v8/finance/chart/%s?range=15y&interval=1d"%urllib.parse.quote(sym)
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":w.UA}),timeout=30))["chart"]["result"][0]
    q=r["indicators"]["quote"][0]
    rows=[(str(datetime.datetime.fromtimestamp(t,IST).date()),o,h,l,c) for t,o,h,l,c in zip(r["timestamp"],q["open"],q["high"],q["low"],q["close"]) if None not in (o,h,l,c)]
    json.dump(rows,open(f,"w")); return rows
NC=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
def bs(S,K,T,v,call):
    if T<=0: return max(S-K,0) if call else max(K-S,0)
    d1=(math.log(S/K)+(0.065+v*v/2)*T)/(v*math.sqrt(T)); d2=d1-v*math.sqrt(T)
    c=S*NC(d1)-K*math.exp(-0.065*T)*NC(d2)
    return c if call else c-S+K*math.exp(-0.065*T)
def ema(x,n):
    k=2/(n+1); o=[x[0]]
    for v in x[1:]: o.append(o[-1]+k*(v-o[-1]))
    return o
def rsi(c,n):
    o=[50]*len(c); g=l=0.0
    for i in range(1,len(c)):
        d=c[i]-c[i-1]; u,dn=max(d,0),max(-d,0)
        if i<=n: g+=u/n; l+=dn/n
        else: g=(g*(n-1)+u)/n; l=(l*(n-1)+dn)/n
        if i>=n: o[i]=100 if l==0 else 100-100/(1+g/l)
    return o
def run(name,sym,step):
    rows=get(sym); n=len(rows)
    d=[r[0] for r in rows]; O=[r[1] for r in rows]; H=[r[2] for r in rows]; L=[r[3] for r in rows]; C=[r[4] for r in rows]
    e20,e50,e200=ema(C,20),ema(C,50),ema(C,200); r2=rsi(C,2); r14=rsi(C,14)
    lr=[0]+[math.log(C[i]/C[i-1]) for i in range(1,n)]
    # weekly user filters
    wk=[datetime.date.fromisoformat(x).isocalendar()[:2] for x in d]
    wH,wL,wC,wEnd=[],[],[],[]; i=0
    while i<n:
        j=i
        while j+1<n and wk[j+1]==wk[i]: j+=1
        wH.append(max(H[i:j+1])); wL.append(min(L[i:j+1])); wC.append(C[j]); wEnd.append(j); i=j+1
    af,as_,ag=2/25,2/53,2/15
    ef=[wC[0]]; es=[wC[0]]
    for c in wC[1:]: ef.append(ef[-1]+af*(c-ef[-1])); es.append(es[-1]+as_*(c-es[-1]))
    mac=[a-b for a,b in zip(ef,es)]; sg=[mac[0]]
    for m in mac[1:]: sg.append(sg[-1]+ag*(m-sg[-1]))
    widx=[0]*n; k=0
    for wi,e in enumerate(wEnd):
        for x in range(k,e+1): widx[x]=wi
        k=e+1
    S={k:[] for k in ["A buy every day in uptrend (baseline)","B dip: RSI2<10 in uptrend","C dip: RSI2<5 in uptrend","D 3 down days in uptrend","E close below lower Bollinger(20,2), uptrend","F gap-down open >0.5% in uptrend","G 20-day breakout","H YOUR rule: weekly %R+MACD + breakout","P short: RSI2>90 in downtrend","Q short: 20-day breakdown"]}
    keys=list(S)
    sig_rows=[]
    for i in range(260,n-6):
        up=C[i]>e200[i] and e20[i]>e50[i]; dn=C[i]<e200[i]
        sd20=(sum((C[i-j]-sum(C[i-19:i+1])/20)**2 for j in range(20))/20)**.5; lb=sum(C[i-19:i+1])/20-2*sd20
        wi=widx[i]; ok=False
        if wi>=210:
            s0=wEnd[wi-1]+1; ph=max(H[s0:i+1]); pl=min(L[s0:i+1])
            hh=max(max(wH[wi-199:wi]),ph); ll=min(min(wL[wi-199:wi]),pl); wr=(hh-C[i])/(hh-ll)*-100
            fm=ef[wi-1]+af*(C[i]-ef[wi-1]); sm=es[wi-1]+as_*(C[i]-es[wi-1]); m=fm-sm; sgl=sg[wi-1]+ag*(m-sg[wi-1])
            ok= wr>-20 and m>sgl and m>0 and C[i]>max(H[i-20:i])
        sig={keys[0]:up,keys[1]:up and r2[i]<10,keys[2]:up and r2[i]<5,keys[3]:up and C[i]<C[i-1]<C[i-2]<C[i-3],
             keys[4]:up and C[i]<lb,keys[5]:up and O[i]<C[i-1]*0.995,keys[6]:C[i]>max(H[i-20:i]) and C[i]>e50[i],keys[7]:ok,
             keys[8]:dn and r2[i]>90,keys[9]:dn and C[i]<min(L[i-20:i])}
        for k_,on in sig.items():
            if on: sig_rows.append((k_,i))
    eras=[d[260],d[260+(n-266)//3],d[260+2*(n-266)//3],d[-1]]
    print("\n===== %s: %s to %s, %d days; eras split at %s and %s =====" % (name,d[260],d[-1],n,eras[1],eras[2]))
    print("%-48s %-5s %5s %6s %7s %6s | win%% by era (1/2/3)"%("strategy","hold","N","WIN%","avg%","PF"))
    res={}
    for k_ in keys:
        lst=[i for kk,i in sig_rows if kk==k_]
        side=-1 if k_[0] in "PQ" else 1
        for h in (1,3,5):
            rs=[(i,side*(C[i+h]/O[i+1]-1)*100) for i in lst]
            if len(rs)<15: continue
            wins=[r for _,r in rs if r>0]; loss=[r for _,r in rs if r<=0]
            pf=sum(wins)/max(-sum(loss),1e-9)
            def era(a,b): 
                x=[r for i,r in rs if a<=d[i]<b]; return (100*sum(r>0 for r in x)/len(x)) if x else float('nan')
            e1,e2,e3=era(eras[0],eras[1]),era(eras[1],eras[2]),era(eras[2],"9999")
            print("%-48s %-5s %5d %6.1f %+7.2f %6.2f | %4.0f / %4.0f / %4.0f"%(k_,"%dd"%h,len(rs),100*len(wins)/len(rs),sum(r for _,r in rs)/len(rs),pf,e1,e2,e3))
            res[(k_,h)]=(rs,)
    # option sims for chosen dips
    print("\n  Simulated options (30 days to expiry, 1%% cost per leg, vol = 20-day realised x 1.1):")
    for k_ in (keys[0],keys[1],keys[2],keys[3],keys[7]):
        lst=[i for kk,i in sig_rows if kk==k_]
        call=[];spr=[]
        for i in lst:
            hv=max(math.sqrt(sum(x*x for x in lr[i-19:i+1])/20*252)*1.1,0.10); S0=O[i+1]
            K=round(S0/step)*step; p0=bs(S0,K,30/365,hv,True)*1.01
            if p0>0: call.append((d[i],(bs(C[i+3],K,(30-3*1.4)/365,hv,True)*0.99/p0-1)*100))
            sd=S0*hv*math.sqrt(30/365); Ks=round((S0-0.5*sd)/step)*step; Kl=min(round((Ks-0.5*sd)/step)*step,Ks-step)
            cr=bs(S0,Ks,30/365,hv,False)*0.99-bs(S0,Kl,30/365,hv,False)*1.01
            wd=Ks-Kl
            if cr>0.002*S0 and cr<0.95*wd and i+21<n:
                pnl=cr-(max(Ks-C[i+21],0)-max(Kl-C[i+21],0)); spr.append((d[i],pnl/(wd-cr)*100))
        def st(x): 
            if not x: return "n=0"
            r=[v for _,v in x]; return "n=%4d win=%4.1f%% avg=%+6.1f%% worst=%+5.0f%%"%(len(r),100*sum(v>0 for v in r)/len(r),sum(r)/len(r),min(r))
        print("   %-46s ATM call 3d: %s"%(k_,st(call)))
        print("   %-46s put credit spread to expiry: %s"%("",st(spr)))
for name,sym,step in (("SENSEX","^BSESN",100),("NIFTY 50","^NSEI",50)):
    run(name,sym,step); time.sleep(1)
