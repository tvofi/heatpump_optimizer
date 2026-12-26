VERDICT: PASS

Decision: whether D2 takes the candidate or the late repair.
command: bash cand/go.sh 1/4 (run detached; command rc=0)
head(candidate)=270a5ff064f180664d48b41365ca7895a426ceb7; job ref=b9597309432dbeeae4914ccdf1fdac1ddd741022
processor: Intel(R) Xeon(R) CPU @ 2.00GHz
python: Python 3.14.7
numpy: 2.5.5

Planned commands:
- setup-fetch-refs: rc=0
- setup-verify-python: rc=0
- setup-worktree-and-cand: rc=0
- wait-idle-box: rc=0
- bash cand/go.sh 1/4: rc=0

cand/table-1.txt (whole):
```
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 23
  87b3510e   missed 691.93 over 461.69 under 0.00 bill 1081.91 kwh 733.56 cpu 256.94 slowest 49.4
  batchD     missed 181.34 over 796.71 under 0.00 bill 1319.72 kwh 951.34 cpu 631.17 slowest 170.3
  ca2af75a   missed 724.23 over 442.91 under 0.03 bill 1077.33 kwh 643.34 cpu 283.65 slowest 82.9
  ca2af75a+repair missed 712.63 over 444.66 under 0.01 bill 1075.83 kwh 652.47 cpu 266.67 slowest 69.1
  candidate  missed 681.22 over 464.61 under 0.00 bill 1076.33 kwh 722.99 cpu 282.93 slowest 54.9
  v11.2.0    missed 1161.02 over 472.17 under 0.00 bill 1003.81 kwh 688.10 cpu 152.09 slowest 22.5

the other houses: 44
  87b3510e   missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 335.81 slowest 64.5
  batchD     missed 38.39 over 480.60 under 775.45 bill 1235.60 kwh 1425.59 cpu 347.95 slowest 66.1
  ca2af75a   missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 395.75 slowest 78.7
  ca2af75a+repair missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 367.13 slowest 75.7
  candidate  missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 366.65 slowest 72.4
  v11.2.0    missed 38.31 over 480.62 under 775.97 bill 1282.82 kwh 1473.35 cpu 587.26 slowest 81.2

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water T h25         house 25                                                                 missed 0.43->1.73 over 1.16->0.70 under 0.00->0.00 bill 88.34->49.78 kwh 28.66->14.05 cpu 4.42->6.31
  rooms T h5          house 5                                                                  missed 0.64->0.15 over 0.01->0.07 under 0.00->0.00 bill 33.17->30.62 kwh 31.01->30.48 cpu 4.55->5.91
  count 2
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms I 125         125 no_valve/zones=False/wood=True/dhw=combi external_station/buffer=l   missed 81.80->0.68 over 5.77->7.05 under 0.00->0.00 bill 36.96->45.60 kwh 29.02->35.36 cpu 4.96->3.03
  rooms I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->2.60 over 9.88->10.45 under 0.00->0.00 bill 38.50->35.95 kwh 28.52->26.09 cpu 8.62->4.50
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->26.89 over 3.06->104.01 under 0.00->0.00 bill 30.11->112.32 kwh 41.50->120.96 cpu 18.13->59.46
  rooms S 841         841 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 198.66->16.81 over 10.16->138.01 under 0.00->0.00 bill 16.79->93.64 kwh 22.84->99.00 cpu 15.92->73.89
  rooms S 861         861 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 171.90->1.11 over 161.79->255.26 under 0.00->0.00 bill 20.63->92.82 kwh 18.88->66.30 cpu 1.63->34.17
  water T c13         cell 13                                                                  missed 2.49->3.59 over 0.13->0.15 under 0.00->0.00 bill 25.89->25.83 kwh 25.35->25.18 cpu 3.60->2.88
  water T c5          cell 5                                                                   missed 0.74->1.29 over 2.03->2.01 under 0.00->0.00 bill 101.42->82.36 kwh 29.81->28.08 cpu 3.82->9.55
  rooms T h9          house 9                                                                  missed 72.83->0.13 over 15.61->16.04 under 0.00->0.00 bill 45.87->42.70 kwh 38.23->35.58 cpu 13.68->35.18
  count 8
  houses without a combi store whose plan is v11.2.0's to the bit: 24 of 44

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 183         183 no_valve/zones=True/wood=False/dhw=combi custom/buffer=absent/valv   missed 6.54->19.10 over 85.62->82.76 under 0.00->0.00 bill 14.34->16.01 kwh 10.66->8.66 cpu 1.66->2.33
  water I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->12.01 over 9.88->5.43 under 0.00->0.00 bill 38.50->34.60 kwh 28.52->21.86 cpu 8.62->7.17
  water T h1          house 1                                                                  missed 1.26->1.84 over 2.48->1.46 under 0.00->0.00 bill 17.12->19.22 kwh 17.63->12.81 cpu 1.54->1.94
  water T h25         house 25                                                                 missed 0.43->2.91 over 1.16->0.00 under 0.00->0.00 bill 88.34->64.16 kwh 28.66->10.69 cpu 4.42->7.46
  count 4
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 183         183 no_valve/zones=True/wood=False/dhw=combi custom/buffer=absent/valv   missed 6.54->19.10 over 85.62->82.76 under 0.00->0.00 bill 14.34->16.01 kwh 10.66->8.66 cpu 1.66->2.65
  water I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->12.01 over 9.88->5.43 under 0.00->0.00 bill 38.50->34.60 kwh 28.52->21.86 cpu 8.62->7.59
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->178.54 over 3.06->4.61 under 0.00->0.00 bill 30.11->31.07 kwh 41.50->42.82 cpu 18.13->11.34
  water T h1          house 1                                                                  missed 1.26->1.84 over 2.48->1.46 under 0.00->0.00 bill 17.12->19.22 kwh 17.63->12.81 cpu 1.54->1.94
  water T h25         house 25                                                                 missed 0.43->2.91 over 1.16->0.00 under 0.00->0.00 bill 88.34->64.16 kwh 28.66->10.69 cpu 4.42->7.08
  count 5
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->178.54 over 3.06->4.61 under 0.00->0.00 bill 30.11->31.07 kwh 41.50->42.82 cpu 18.13->10.94
  water T h25         house 25                                                                 missed 0.43->1.94 over 1.16->0.72 under 0.00->0.00 bill 88.34->51.50 kwh 28.66->14.52 cpu 4.42->7.04
  count 2
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 44 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, start price', 46.56), ('87b3510e', 'D minimal + pump outlet 55 C, combi, start price', 49.4), ('87b3510e', 'D two tank + wood coil, start price', 59.63), ('87b3510e', 'D two tank + wood coil, start price', 64.5), ('87b3510e', 'I 685', 35.92), ('87b3510e', 'R real winter_cold', 37.33), ('87b3510e', 'R real winter_cold', 43.95), ('87b3510e', 'X row 6', 30.4), ('87b3510e', 'X row 6', 31.0), ('batchD', 'D minimal + pump outlet 55 C, combi, quiet hours', 66.75), ('batchD', 'D minimal + pump outlet 55 C, combi, quiet hours', 68.85), ('batchD', 'D minimal + pump outlet 55 C, combi, start price', 159.8), ('batchD', 'D minimal + pump outlet 55 C, combi, start price', 170.34), ('batchD', 'D two tank + wood coil, start price', 59.2), ('batchD', 'D two tank + wood coil, start price', 66.09), ('batchD', 'I 223', 40.52), ('batchD', 'I 223', 46.28), ('batchD', 'R real winter_cold', 39.26), ('batchD', 'R real winter_cold', 45.92), ('batchD', 'S 833', 56.28), ('batchD', 'S 833', 62.64), ('batchD', 'S 841', 56.06), ('batchD', 'S 841', 91.72), ('batchD', 'S 861', 33.07), ('batchD', 'S 861', 35.27), ('batchD', 'T h9', 42.7), ('batchD', 'X row 6', 30.36), ('batchD', 'X row 6', 31.83), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, quiet hours', 51.35), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, quiet hours', 54.84), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, start price', 75.92), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, start price', 82.86), ('ca2af75a', 'D two tank + wood coil, start price', 70.02), ('ca2af75a', 'D two tank + wood coil, start price', 78.67), ('ca2af75a', 'D two tank, pins', 31.49), ('ca2af75a', 'R real winter_cold', 46.29), ('ca2af75a', 'R real winter_cold', 52.72), ('ca2af75a', 'X row 6', 36.38), ('ca2af75a', 'X row 6', 36.66), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, quiet hours', 50.18), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, quiet hours', 52.94), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, start price', 66.88), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, start price', 69.09), ('ca2af75a+repair', 'D two tank + wood coil, start price', 63.54), ('ca2af75a+repair', 'D two tank + wood coil, start price', 75.71), ('ca2af75a+repair', 'R real winter_cold', 43.37), ('ca2af75a+repair', 'R real winter_cold', 47.36), ('ca2af75a+repair', 'X row 6', 32.84), ('ca2af75a+repair', 'X row 6', 33.22), ('candidate', 'D minimal + pump outlet 55 C, combi, start price', 52.92), ('candidate', 'D minimal + pump outlet 55 C, combi, start price', 54.87), ('candidate', 'D two tank + wood coil, start price', 63.98), ('candidate', 'D two tank + wood coil, start price', 72.44), ('candidate', 'D two tank, pins', 30.07), ('candidate', 'I 685', 30.66), ('candidate', 'I 685', 37.02), ('candidate', 'R real winter_cold', 42.21), ('candidate', 'R real winter_cold', 49.41), ('candidate', 'X row 6', 33.01), ('candidate', 'X row 6', 33.79), ('v11.2.0', 'D two tank + valve smart_write, quiet hours', 33.47), ('v11.2.0', 'D two tank + valve smart_write, start price', 41.65), ('v11.2.0', 'D two tank + valve smart_write, start price', 72.25), ('v11.2.0', 'D two tank + wood coil, start price', 46.27), ('v11.2.0', 'D two tank + wood coil, start price', 53.97), ('v11.2.0', 'D two tank, learned leaky, pump worse', 40.58), ('v11.2.0', 'D two tank, own solar', 33.89), ('v11.2.0', 'D two tank, own solar', 36.27), ('v11.2.0', 'D two tank, pins', 30.77), ('v11.2.0', 'D two tank, pins', 39.35), ('v11.2.0', 'R real winter_cold', 36.44), ('v11.2.0', 'R real winter_cold', 54.5), ('v11.2.0', 'X row 34', 49.73), ('v11.2.0', 'X row 34', 81.21), ('v11.2.0', 'X row 46', 31.64), ('v11.2.0', 'X row 46', 33.61), ('v11.2.0', 'X row 6', 56.17), ('v11.2.0', 'X row 6', 58.89)]
```

Console text (whole):
```
== fetch refs
rc=0
== py
Python 3.14.7
verified 14 pinned packages
py rc=0
== worktree
Preparing worktree (detached HEAD 270a5ff064)
Updating files:  10% (2448/23349)
Updating files:  11% (2569/23349)
Updating files:  12% (2802/23349)
Updating files:  13% (3036/23349)
Updating files:  14% (3269/23349)
Updating files:  15% (3503/23349)
Updating files:  16% (3736/23349)
Updating files:  17% (3970/23349)
Updating files:  18% (4203/23349)
Updating files:  19% (4437/23349)
Updating files:  20% (4670/23349)
Updating files:  21% (4904/23349)
Updating files:  22% (5137/23349)
Updating files:  23% (5371/23349)
Updating files:  24% (5604/23349)
Updating files:  25% (5838/23349)
Updating files:  26% (6071/23349)
Updating files:  27% (6305/23349)
Updating files:  28% (6538/23349)
Updating files:  29% (6772/23349)
Updating files:  30% (7005/23349)
Updating files:  30% (7044/23349)
Updating files:  31% (7239/23349)
Updating files:  32% (7472/23349)
Updating files:  33% (7706/23349)
Updating files:  34% (7939/23349)
Updating files:  35% (8173/23349)
Updating files:  36% (8406/23349)
Updating files:  37% (8640/23349)
Updating files:  38% (8873/23349)
Updating files:  39% (9107/23349)
Updating files:  40% (9340/23349)
Updating files:  41% (9574/23349)
Updating files:  42% (9807/23349)
Updating files:  43% (10041/23349)
Updating files:  44% (10274/23349)
Updating files:  45% (10508/23349)
Updating files:  46% (10741/23349)
Updating files:  47% (10975/23349)
Updating files:  48% (11208/23349)
Updating files:  49% (11442/23349)
Updating files:  49% (11656/23349)
Updating files:  50% (11675/23349)
Updating files:  51% (11908/23349)
Updating files:  52% (12142/23349)
Updating files:  53% (12375/23349)
Updating files:  54% (12609/23349)
Updating files:  55% (12842/23349)
Updating files:  56% (13076/23349)
Updating files:  57% (13309/23349)
Updating files:  58% (13543/23349)
Updating files:  59% (13776/23349)
Updating files:  60% (14010/23349)
Updating files:  61% (14243/23349)
Updating files:  62% (14477/23349)
Updating files:  63% (14710/23349)
Updating files:  64% (14944/23349)
Updating files:  65% (15177/23349)
Updating files:  66% (15411/23349)
Updating files:  67% (15644/23349)
Updating files:  68% (15878/23349)
Updating files:  69% (16111/23349)
Updating files:  70% (16345/23349)
Updating files:  71% (16578/23349)
Updating files:  72% (16812/23349)
Updating files:  73% (17045/23349)
Updating files:  74% (17279/23349)
Updating files:  75% (17512/23349)
Updating files:  76% (17746/23349)
Updating files:  77% (17979/23349)
Updating files:  78% (18213/23349)
Updating files:  79% (18446/23349)
Updating files:  80% (18680/23349)
Updating files:  81% (18913/23349)
Updating files:  82% (19147/23349)
Updating files:  83% (19380/23349)
Updating files:  84% (19614/23349)
Updating files:  85% (19847/23349)
Updating files:  86% (20081/23349)
Updating files:  87% (20314/23349)
Updating files:  88% (20548/23349)
Updating files:  89% (20781/23349)
Updating files:  90% (21015/23349)
Updating files:  91% (21248/23349)
Updating files:  92% (21482/23349)
Updating files:  93% (21715/23349)
Updating files:  94% (21949/23349)
Updating files:  95% (22182/23349)
Updating files:  96% (22416/23349)
Updating files:  97% (22649/23349)
Updating files:  98% (22883/23349)
Updating files:  99% (23116/23349)
Updating files:  99% (23339/23349)
Updating files: 100% (23349/23349)
Updating files: 100% (23349/23349), done.
HEAD is now at 270a5ff064 A combi store's charge is limited where the step ends, not where it starts
rc=0
model name	: Intel(R) Xeon(R) CPU @ 2.00GHz
1
ca2af75a+repair done 15:16
candidate done 15:17
ca2af75a done 15:18
v11.2.0 done 15:21
87b3510e done 15:50
batchD done 16:04
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 23
  87b3510e   missed 691.93 over 461.69 under 0.00 bill 1081.91 kwh 733.56 cpu 256.94 slowest 49.4
  batchD     missed 181.34 over 796.71 under 0.00 bill 1319.72 kwh 951.34 cpu 631.17 slowest 170.3
  ca2af75a   missed 724.23 over 442.91 under 0.03 bill 1077.33 kwh 643.34 cpu 283.65 slowest 82.9
  ca2af75a+repair missed 712.63 over 444.66 under 0.01 bill 1075.83 kwh 652.47 cpu 266.67 slowest 69.1
  candidate  missed 681.22 over 464.61 under 0.00 bill 1076.33 kwh 722.99 cpu 282.93 slowest 54.9
  v11.2.0    missed 1161.02 over 472.17 under 0.00 bill 1003.81 kwh 688.10 cpu 152.09 slowest 22.5

the other houses: 44
  87b3510e   missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 335.81 slowest 64.5
  batchD     missed 38.39 over 480.60 under 775.45 bill 1235.60 kwh 1425.59 cpu 347.95 slowest 66.1
  ca2af75a   missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 395.75 slowest 78.7
  ca2af75a+repair missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 367.13 slowest 75.7
  candidate  missed 38.39 over 480.60 under 775.45 bill 1230.29 kwh 1471.59 cpu 366.65 slowest 72.4
  v11.2.0    missed 38.31 over 480.62 under 775.97 bill 1282.82 kwh 1473.35 cpu 587.26 slowest 81.2

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water T h25         house 25                                                                 missed 0.43->1.73 over 1.16->0.70 under 0.00->0.00 bill 88.34->49.78 kwh 28.66->14.05 cpu 4.42->6.31
  rooms T h5          house 5                                                                  missed 0.64->0.15 over 0.01->0.07 under 0.00->0.00 bill 33.17->30.62 kwh 31.01->30.48 cpu 4.55->5.91
  count 2
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms I 125         125 no_valve/zones=False/wood=True/dhw=combi external_station/buffer=l   missed 81.80->0.68 over 5.77->7.05 under 0.00->0.00 bill 36.96->45.60 kwh 29.02->35.36 cpu 4.96->3.03
  rooms I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->2.60 over 9.88->10.45 under 0.00->0.00 bill 38.50->35.95 kwh 28.52->26.09 cpu 8.62->4.50
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->26.89 over 3.06->104.01 under 0.00->0.00 bill 30.11->112.32 kwh 41.50->120.96 cpu 18.13->59.46
  rooms S 841         841 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 198.66->16.81 over 10.16->138.01 under 0.00->0.00 bill 16.79->93.64 kwh 22.84->99.00 cpu 15.92->73.89
  rooms S 861         861 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 171.90->1.11 over 161.79->255.26 under 0.00->0.00 bill 20.63->92.82 kwh 18.88->66.30 cpu 1.63->34.17
  water T c13         cell 13                                                                  missed 2.49->3.59 over 0.13->0.15 under 0.00->0.00 bill 25.89->25.83 kwh 25.35->25.18 cpu 3.60->2.88
  water T c5          cell 5                                                                   missed 0.74->1.29 over 2.03->2.01 under 0.00->0.00 bill 101.42->82.36 kwh 29.81->28.08 cpu 3.82->9.55
  rooms T h9          house 9                                                                  missed 72.83->0.13 over 15.61->16.04 under 0.00->0.00 bill 45.87->42.70 kwh 38.23->35.58 cpu 13.68->35.18
  count 8
  houses without a combi store whose plan is v11.2.0's to the bit: 24 of 44

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 183         183 no_valve/zones=True/wood=False/dhw=combi custom/buffer=absent/valv   missed 6.54->19.10 over 85.62->82.76 under 0.00->0.00 bill 14.34->16.01 kwh 10.66->8.66 cpu 1.66->2.33
  water I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->12.01 over 9.88->5.43 under 0.00->0.00 bill 38.50->34.60 kwh 28.52->21.86 cpu 8.62->7.17
  water T h1          house 1                                                                  missed 1.26->1.84 over 2.48->1.46 under 0.00->0.00 bill 17.12->19.22 kwh 17.63->12.81 cpu 1.54->1.94
  water T h25         house 25                                                                 missed 0.43->2.91 over 1.16->0.00 under 0.00->0.00 bill 88.34->64.16 kwh 28.66->10.69 cpu 4.42->7.46
  count 4
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 183         183 no_valve/zones=True/wood=False/dhw=combi custom/buffer=absent/valv   missed 6.54->19.10 over 85.62->82.76 under 0.00->0.00 bill 14.34->16.01 kwh 10.66->8.66 cpu 1.66->2.65
  water I 685         685 two_tank_4way/zones=True/wood=True/dhw=combi external_station/buff   missed 6.39->12.01 over 9.88->5.43 under 0.00->0.00 bill 38.50->34.60 kwh 28.52->21.86 cpu 8.62->7.59
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->178.54 over 3.06->4.61 under 0.00->0.00 bill 30.11->31.07 kwh 41.50->42.82 cpu 18.13->11.34
  water T h1          house 1                                                                  missed 1.26->1.84 over 2.48->1.46 under 0.00->0.00 bill 17.12->19.22 kwh 17.63->12.81 cpu 1.54->1.94
  water T h25         house 25                                                                 missed 0.43->2.91 over 1.16->0.00 under 0.00->0.00 bill 88.34->64.16 kwh 28.66->10.69 cpu 4.42->7.08
  count 5
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms S 833         833 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 185.24->178.54 over 3.06->4.61 under 0.00->0.00 bill 30.11->31.07 kwh 41.50->42.82 cpu 18.13->10.94
  water T h25         house 25                                                                 missed 0.43->1.94 over 1.16->0.72 under 0.00->0.00 bill 88.34->51.50 kwh 28.66->14.52 cpu 4.42->7.04
  count 2
  houses without a combi store whose plan is v11.2.0's to the bit: 22 of 44

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 44 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, start price', 46.56), ('87b3510e', 'D minimal + pump outlet 55 C, combi, start price', 49.4), ('87b3510e', 'D two tank + wood coil, start price', 59.63), ('87b3510e', 'D two tank + wood coil, start price', 64.5), ('87b3510e', 'I 685', 35.92), ('87b3510e', 'R real winter_cold', 37.33), ('87b3510e', 'R real winter_cold', 43.95), ('87b3510e', 'X row 6', 30.4), ('87b3510e', 'X row 6', 31.0), ('batchD', 'D minimal + pump outlet 55 C, combi, quiet hours', 66.75), ('batchD', 'D minimal + pump outlet 55 C, combi, quiet hours', 68.85), ('batchD', 'D minimal + pump outlet 55 C, combi, start price', 159.8), ('batchD', 'D minimal + pump outlet 55 C, combi, start price', 170.34), ('batchD', 'D two tank + wood coil, start price', 59.2), ('batchD', 'D two tank + wood coil, start price', 66.09), ('batchD', 'I 223', 40.52), ('batchD', 'I 223', 46.28), ('batchD', 'R real winter_cold', 39.26), ('batchD', 'R real winter_cold', 45.92), ('batchD', 'S 833', 56.28), ('batchD', 'S 833', 62.64), ('batchD', 'S 841', 56.06), ('batchD', 'S 841', 91.72), ('batchD', 'S 861', 33.07), ('batchD', 'S 861', 35.27), ('batchD', 'T h9', 42.7), ('batchD', 'X row 6', 30.36), ('batchD', 'X row 6', 31.83), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, quiet hours', 51.35), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, quiet hours', 54.84), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, start price', 75.92), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, start price', 82.86), ('ca2af75a', 'D two tank + wood coil, start price', 70.02), ('ca2af75a', 'D two tank + wood coil, start price', 78.67), ('ca2af75a', 'D two tank, pins', 31.49), ('ca2af75a', 'R real winter_cold', 46.29), ('ca2af75a', 'R real winter_cold', 52.72), ('ca2af75a', 'X row 6', 36.38), ('ca2af75a', 'X row 6', 36.66), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, quiet hours', 50.18), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, quiet hours', 52.94), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, start price', 66.88), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, start price', 69.09), ('ca2af75a+repair', 'D two tank + wood coil, start price', 63.54), ('ca2af75a+repair', 'D two tank + wood coil, start price', 75.71), ('ca2af75a+repair', 'R real winter_cold', 43.37), ('ca2af75a+repair', 'R real winter_cold', 47.36), ('ca2af75a+repair', 'X row 6', 32.84), ('ca2af75a+repair', 'X row 6', 33.22), ('candidate', 'D minimal + pump outlet 55 C, combi, start price', 52.92), ('candidate', 'D minimal + pump outlet 55 C, combi, start price', 54.87), ('candidate', 'D two tank + wood coil, start price', 63.98), ('candidate', 'D two tank + wood coil, start price', 72.44), ('candidate', 'D two tank, pins', 30.07), ('candidate', 'I 685', 30.66), ('candidate', 'I 685', 37.02), ('candidate', 'R real winter_cold', 42.21), ('candidate', 'R real winter_cold', 49.41), ('candidate', 'X row 6', 33.01), ('candidate', 'X row 6', 33.79), ('v11.2.0', 'D two tank + valve smart_write, quiet hours', 33.47), ('v11.2.0', 'D two tank + valve smart_write, start price', 41.65), ('v11.2.0', 'D two tank + valve smart_write, start price', 72.25), ('v11.2.0', 'D two tank + wood coil, start price', 46.27), ('v11.2.0', 'D two tank + wood coil, start price', 53.97), ('v11.2.0', 'D two tank, learned leaky, pump worse', 40.58), ('v11.2.0', 'D two tank, own solar', 33.89), ('v11.2.0', 'D two tank, own solar', 36.27), ('v11.2.0', 'D two tank, pins', 30.77), ('v11.2.0', 'D two tank, pins', 39.35), ('v11.2.0', 'R real winter_cold', 36.44), ('v11.2.0', 'R real winter_cold', 54.5), ('v11.2.0', 'X row 34', 49.73), ('v11.2.0', 'X row 34', 81.21), ('v11.2.0', 'X row 46', 31.64), ('v11.2.0', 'X row 46', 33.61), ('v11.2.0', 'X row 6', 56.17), ('v11.2.0', 'X row 6', 58.89)]
go.sh 1/4 ends rc 0
```
