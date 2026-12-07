# Trading lab (paper only)

Self-checking strategy research for the Sensex and Nifty. It never places orders.

    python3 lab/lab.py learn    # invents rule combinations, picks them on older data, tests ONCE on newer unseen data
    python3 lab/lab.py plan     # tomorrow's paper plan from promoted rules, or NO TRADE
    python3 lab/lab.py update   # fills in results of past paper trades (journal.csv)
    python3 lab/lab.py review   # live paper record; a rule is demoted if its average is below zero after 10+ trades

Honesty gates: one position at a time (no overlapping trades), costs included, a rule must beat plain buy-and-hold
on BOTH indexes on unseen data, and the t-statistic must clear a threshold that corrects for the number of tests.
If nothing passes, the answer is NO TRADE. Nothing here guarantees profit.

Limits: Sensex and Nifty move almost together, so the second index is a weak confirmation; the unseen period is
mostly a rising market; only index-level returns are tested, not real option prices.
