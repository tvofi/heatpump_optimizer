Batch B 34c7dc7bb5f9291bd224e744c585fd4763686c79 against main 4230235afbe0edc4e69dd97d00a50e8d09b10683, around the stress scenario shoulder/tariff+cycle.
Machine: Apple silicon, macOS; solver figures differ between machines. Counts only, no times. Unsigned measurement, not a review verdict.
"main" is batch B's code with main's peak sum put back (sum=hard). Main's own code gives the same published price and the same evaluations in 22 of 22 cells.
A price is the solve's own final objective, kr, start cost included; "main's price" uses main's peak sum, "B's price" batch B's (#4659).

1. Cause of the loss: not the starting points and not the descent, but which descent is handed on. Seven descents run on a price without the
   start cost; only the lowest goes to _commit_runs, which turns it into runs and counts starts. Started only from main's plan, B stays at 18.8515.
   With main's plan added to its seven starts it still ships 19.8255. B's seven, before -> after that stage: 14.7431 -> 19.8255 (shipped),
   14.7696 -> 18.7817, 14.8315 -> 20.8875, 14.8660 -> 20.6649, 14.8775 -> 20.9162, 14.9032 -> 20.8153, 15.0322 -> 19.8991. Main's plan costs 18.8649 at B's price.
2. Main chooses the same way; in this scenario its first descent is also its best.
3. Width: the tables below. Without a cycling cost no cell loses. With one, the loss is about 1 kr at 21.0 C and 20.5 C at the start.

Table A, the corrected one, 22 cells. The two cells with another buffer temperature are out: they give the known scenario's figures to the last digit,
so they counted it twice. The known scenario ("base") is in once, and two cells with another room temperature, named before their result, are in.

cell               main@mainprice  B@mainprice   diff   main@Bprice  B@Bprice   diff   evals main->B
price0.9                18.8331      17.7703  -1.0628      18.8331      17.7706  -1.0625   2078->1828  main's own code: same
price1.1                20.9764      20.9850  +0.0085      21.0210      20.9850  -0.0360   2358->2050  main's own code: same
peak15                  19.0557      19.0222  -0.0335      19.0896      19.0223  -0.0673   2330->2062  main's own code: same
peak25                  20.8323      20.8323  +0.0000      20.8323      20.8323  +0.0000   2584->2334  main's own code: same
thr2.5                  30.0053      29.9298  -0.0755      30.0053      29.9299  -0.0754   2242->1910  main's own code: same
thr3.5                  14.7597      14.7528  -0.0069      14.7597      14.7528  -0.0069   2540->2116  main's own code: same
tank47                  19.7827      19.7334  -0.0493      19.7948      19.7336  -0.0613   2122->2456  main's own code: same
tank53                  19.4590      19.4761  +0.0171      19.4708      19.4762  +0.0055   2302->1870  main's own code: same
nocycle                 15.4882      15.4006  -0.0877      15.5500      15.4006  -0.1494   1598->1670  main's own code: same
nocycle-price0.9        14.5205      14.3002  -0.2203      14.5776      14.3004  -0.2772   1690->1622  main's own code: same
nocycle-price1.1        16.4147      16.3049  -0.1098      16.4384      16.3051  -0.1334   1790->1808  main's own code: same
nocycle-peak15          14.2943      14.2061  -0.0881      14.3016      14.2063  -0.0953   1796->2070  main's own code: same
nocycle-peak25          16.5841      16.3834  -0.2008      16.6404      16.3834  -0.2570   1714->1706  main's own code: same
nocycle-thr2.5          25.3615      25.3412  -0.0202      25.5503      25.3412  -0.2091   1700->1370  main's own code: same
nocycle-tank47          15.5822      15.4931  -0.0890      15.6046      15.4932  -0.1113   1970->1540  main's own code: same
winter                 156.4275     156.1825  -0.2450     157.5468     156.1825  -1.3642   1828->2046  main's own code: same
winter-nocycle         154.5997     154.4425  -0.1572     154.9231     154.4426  -0.4804   2026->2336  main's own code: same
cycle0.5                16.8468      17.3251  +0.4783      16.8649      17.3255  +0.4606   2430->2238  main's own code: same
cycle2                  22.8468      23.0053  +0.1585      22.8649      23.0053  +0.1403   2496->2102  main's own code: same
base                    18.8468      19.8254  +0.9786      18.8649      19.8255  +0.9606   2430->2134  main's own code: same
room20.5                19.0589      20.1322  +1.0732      19.1013      20.1322  +1.0309   1918->1814  main's own code: same
room21.5                18.6647      18.7040  +0.0393      18.6832      18.7040  +0.0209   2126->1744  main's own code: same
all at main's price: cells 22, B lower 14, B higher 7, equal 1, mean +0.0140, worst +1.0732, best -1.0628
all at B's price: cells 22, B lower 15, B higher 6, equal 1, mean -0.0804, worst +1.0309, best -1.3642
with cycling cost at main's price: cells 14, B lower 6, B higher 7, equal 1, mean +0.0915, worst +1.0732, best -1.0628
with cycling cost at B's price: cells 14, B lower 7, B higher 6, equal 1, mean -0.0039, worst +1.0309, best -1.3642
without at main's price: cells 8, B lower 8, B higher 0, equal 0, mean -0.1216, worst -0.0202, best -0.2203
without at B's price: cells 8, B lower 8, B higher 0, equal 0, mean -0.2141, worst -0.0953, best -0.4804

Table B, the 21 cells as first chosen ("base" is listed but not counted).

cell               main@mainprice  B@mainprice   diff   main@Bprice  B@Bprice   diff   evals main->B
price0.9                18.8331      17.7703  -1.0628      18.8331      17.7706  -1.0625   2078->1828
price1.1                20.9764      20.9850  +0.0085      21.0210      20.9850  -0.0360   2358->2050
peak15                  19.0557      19.0222  -0.0335      19.0896      19.0223  -0.0673   2330->2062
peak25                  20.8323      20.8323  +0.0000      20.8323      20.8323  +0.0000   2584->2334
thr2.5                  30.0053      29.9298  -0.0755      30.0053      29.9299  -0.0754   2242->1910
thr3.5                  14.7597      14.7528  -0.0069      14.7597      14.7528  -0.0069   2540->2116
tank47                  19.7827      19.7334  -0.0493      19.7948      19.7336  -0.0613   2122->2456
tank53                  19.4590      19.4761  +0.0171      19.4708      19.4762  +0.0055   2302->1870
buffer35                18.8468      19.8254  +0.9786      18.8649      19.8255  +0.9606   2264->2314
buffer45                18.8468      19.8254  +0.9786      18.8649      19.8255  +0.9606   2418->2174
nocycle                 15.4882      15.4006  -0.0877      15.5500      15.4006  -0.1494   1598->1670
nocycle-price0.9        14.5205      14.3002  -0.2203      14.5776      14.3004  -0.2772   1690->1622
nocycle-price1.1        16.4147      16.3049  -0.1098      16.4384      16.3051  -0.1334   1790->1808
nocycle-peak15          14.2943      14.2061  -0.0881      14.3016      14.2063  -0.0953   1796->2070
nocycle-peak25          16.5841      16.3834  -0.2008      16.6404      16.3834  -0.2570   1714->1706
nocycle-thr2.5          25.3615      25.3412  -0.0202      25.5503      25.3412  -0.2091   1700->1370
nocycle-tank47          15.5822      15.4931  -0.0890      15.6046      15.4932  -0.1113   1970->1540
winter                 156.4275     156.1825  -0.2450     157.5468     156.1825  -1.3642   1828->2046
winter-nocycle         154.5997     154.4425  -0.1572     154.9231     154.4426  -0.4804   2026->2336
cycle0.5                16.8468      17.3251  +0.4783      16.8649      17.3255  +0.4606   2430->2238
cycle2                  22.8468      23.0053  +0.1585      22.8649      23.0053  +0.1403   2496->2102
base                    18.8468      19.8254  +0.9786      18.8649      19.8255  +0.9606   2430->2134
all at main's price: cells 21, B lower 14, B higher 6, equal 1, mean +0.0083, worst +0.9786, best -1.0628
all at B's price: cells 21, B lower 15, B higher 5, equal 1, mean -0.0885, worst +0.9606, best -1.3642
with cycling cost at main's price: cells 13, B lower 6, B higher 6, equal 1, mean +0.0882, worst +0.9786, best -1.0628
with cycling cost at B's price: cells 13, B lower 7, B higher 5, equal 1, mean -0.0112, worst +0.9606, best -1.3642
without at main's price: cells 8, B lower 8, B higher 0, equal 0, mean -0.1216, worst -0.0202, best -0.2203
without at B's price: cells 8, B lower 8, B higher 0, equal 0, mean -0.2141, worst -0.0953, best -0.4804

What committing more descents gives. "Commit k": the k lowest descents, each through the whole of _commit_runs, the lowest final price kept.
Best end = the lowest that all seven reach. Table A's cells.

commit the k lowest descents, main's sum
  with cycling, k=1: best end in 6 of 14, mean above best 0.5227, worst 1.6212, extra evaluations 0.0 %, worst cell 0.0 %
  with cycling, k=2: best end in 6 of 14, mean above best 0.5180, worst 1.6212, extra evaluations 12.6 %, worst cell 17.8 %
  with cycling, k=3: best end in 9 of 14, mean above best 0.3088, worst 1.3936, extra evaluations 21.9 %, worst cell 37.1 %
  with cycling, k=4: best end in 12 of 14, mean above best 0.0926, worst 0.6666, extra evaluations 35.7 %, worst cell 60.7 %
  with cycling, k=7: best end in 14 of 14, mean above best 0.0000, worst 0.0000, extra evaluations 78.3 %, worst cell 135.1 %
  without cycling, k=1: best end in 8 of 8, mean above best 0.0000, worst 0.0000, extra evaluations 0.0 %, worst cell 0.0 %
commit the k lowest descents, batch B's sum
  with cycling, k=1: best end in 2 of 14, mean above best 0.6478, worst 1.7162, extra evaluations 0.0 %, worst cell 0.0 %
  with cycling, k=2: best end in 8 of 14, mean above best 0.3655, worst 1.5528, extra evaluations 12.5 %, worst cell 18.4 %
  with cycling, k=3: best end in 12 of 14, mean above best 0.1524, worst 1.5389, extra evaluations 23.7 %, worst cell 34.5 %
  with cycling, k=4: best end in 12 of 14, mean above best 0.1524, worst 1.5389, extra evaluations 35.9 %, worst cell 43.5 %
  with cycling, k=7: best end in 14 of 14, mean above best 0.0000, worst 0.0000, extra evaluations 72.9 %, worst cell 92.1 %
  without cycling, k=1: best end in 8 of 8, mean above best 0.0000, worst 0.0000, extra evaluations 0.0 %, worst cell 0.0 %

The same for batch B against main's plan, both at B's price, all 22 cells:
k=1: lower 15, higher 6 of 22, mean -0.0804, worst +1.0309; higher at {'tank53': 0.005, 'cycle0.5': 0.461, 'cycle2': 0.14, 'base': 0.961, 'room20.5': 1.031, 'room21.5': 0.021}
k=2: lower 20, higher 1 of 22, mean -0.2601, worst +0.9903; higher at {'room20.5': 0.99}
k=3: lower 21, higher 1 of 22, mean -0.3957, worst +0.9903; higher at {'room20.5': 0.99}
k=4: lower 21, higher 1 of 22, mean -0.3957, worst +0.9903; higher at {'room20.5': 0.99}
k=7: lower 21, higher 1 of 22, mean -0.4926, worst +0.9903; higher at {'room20.5': 0.99}
At room20.5 none of B's seven descents reaches main's plan, so handing on more of them does not repair that cell.

Run: from an export of a commit's custom_components and tests, python3 basin.py <that folder> <out.json> <name>[,key=value]... ; the cells are in cells.txt,
each run as <cell>/hard,sum=hard,each=1,<key=value> and <cell>/blend,each=1,<key=value>; then table.py and k.py on the results.
