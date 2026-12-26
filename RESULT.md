VERDICT: PASS

Decision: whether D2 takes the candidate or the late repair.
command: bash cand/go.sh 0/4 (run detached; command rc=0)
head(candidate)=270a5ff064f180664d48b41365ca7895a426ceb7; job ref=b9597309432dbeeae4914ccdf1fdac1ddd741022
processor: Intel(R) Xeon(R) CPU @ 2.00GHz
python: Python 3.14.7
numpy: 2.5.5

Planned commands:
- fetch refs and verify probe/job-d2-cand: rc=0
- check Python 3.14 & requirements-ci.txt pins: rc=0
- create worktree and lay cand/ over checkout: rc=0
- bash cand/go.sh 0/4: rc=0
- privacy check (ref_privacy.py): rc=0

Console text (whole):
```
== fetch refs
rc=0
== py
Python 3.14.7
No broken requirements found.
pip rc=0
== worktree
Preparing worktree (detached HEAD 0bba755927)
Updating files:  12% (2951/23658)
Updating files:  13% (3076/23658)
Updating files:  14% (3313/23658)
Updating files:  15% (3549/23658)
Updating files:  16% (3786/23658)
Updating files:  17% (4022/23658)
Updating files:  18% (4259/23658)
Updating files:  19% (4496/23658)
Updating files:  20% (4732/23658)
Updating files:  21% (4969/23658)
Updating files:  22% (5205/23658)
Updating files:  23% (5442/23658)
Updating files:  24% (5678/23658)
Updating files:  25% (5915/23658)
Updating files:  26% (6152/23658)
Updating files:  27% (6388/23658)
Updating files:  28% (6625/23658)
Updating files:  29% (6861/23658)
Updating files:  30% (7098/23658)
Updating files:  31% (7334/23658)
Updating files:  31% (7377/23658)
Updating files:  32% (7571/23658)
Updating files:  33% (7808/23658)
Updating files:  34% (8044/23658)
Updating files:  35% (8281/23658)
Updating files:  36% (8517/23658)
Updating files:  37% (8754/23658)
Updating files:  38% (8991/23658)
Updating files:  39% (9227/23658)
Updating files:  40% (9464/23658)
Updating files:  41% (9700/23658)
Updating files:  42% (9937/23658)
Updating files:  43% (10173/23658)
Updating files:  44% (10410/23658)
Updating files:  45% (10647/23658)
Updating files:  46% (10883/23658)
Updating files:  47% (11120/23658)
Updating files:  48% (11356/23658)
Updating files:  49% (11593/23658)
Updating files:  50% (11829/23658)
Updating files:  51% (12066/23658)
Updating files:  52% (12303/23658)
Updating files:  53% (12539/23658)
Updating files:  54% (12776/23658)
Updating files:  55% (13012/23658)
Updating files:  56% (13249/23658)
Updating files:  57% (13486/23658)
Updating files:  58% (13722/23658)
Updating files:  59% (13959/23658)
Updating files:  60% (14195/23658)
Updating files:  61% (14432/23658)
Updating files:  62% (14668/23658)
Updating files:  63% (14905/23658)
Updating files:  63% (14917/23658)
Updating files:  64% (15142/23658)
Updating files:  65% (15378/23658)
Updating files:  66% (15615/23658)
Updating files:  67% (15851/23658)
Updating files:  68% (16088/23658)
Updating files:  69% (16325/23658)
Updating files:  70% (16561/23658)
Updating files:  71% (16798/23658)
Updating files:  72% (17034/23658)
Updating files:  73% (17271/23658)
Updating files:  74% (17507/23658)
Updating files:  75% (17744/23658)
Updating files:  76% (17981/23658)
Updating files:  77% (18217/23658)
Updating files:  78% (18454/23658)
Updating files:  79% (18690/23658)
Updating files:  80% (18927/23658)
Updating files:  81% (19163/23658)
Updating files:  82% (19400/23658)
Updating files:  83% (19637/23658)
Updating files:  84% (19873/23658)
Updating files:  85% (20110/23658)
Updating files:  86% (20346/23658)
Updating files:  87% (20583/23658)
Updating files:  88% (20820/23658)
Updating files:  89% (21056/23658)
Updating files:  90% (21293/23658)
Updating files:  91% (21529/23658)
Updating files:  92% (21766/23658)
Updating files:  93% (22002/23658)
Updating files:  94% (22239/23658)
Updating files:  95% (22476/23658)
Updating files:  96% (22712/23658)
Updating files:  97% (22949/23658)
Updating files:  98% (23185/23658)
Updating files:  99% (23422/23658)
Updating files: 100% (23658/23658)
Updating files: 100% (23658/23658), done.
HEAD is now at 0bba755927 Merge pull request #4937 from tvofi/fix/r12-batch-outside
rc=0
== cand/go.sh 0/4
model name	: Intel(R) Xeon(R) CPU @ 2.00GHz
1
ca2af75a+repair done 14:44
ca2af75a done 14:51
candidate done 14:54
v11.2.0 done 15:07
87b3510e done 15:42
batchD done 16:10
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 25
  87b3510e   missed 811.71 over 479.05 under 0.00 bill 968.02 kwh 718.94 cpu 519.81 slowest 231.8
  batchD     missed 191.61 over 915.18 under 0.00 bill 1327.56 kwh 1005.29 cpu 1216.62 slowest 634.0
  ca2af75a   missed 869.52 over 436.80 under 0.02 bill 961.39 kwh 602.28 cpu 504.10 slowest 329.1
  ca2af75a+repair missed 869.72 over 439.18 under 0.01 bill 961.28 kwh 603.20 cpu 425.12 slowest 274.5
  candidate  missed 808.95 over 472.44 under 0.00 bill 917.20 kwh 675.20 cpu 546.93 slowest 284.0
  v11.2.0    missed 1408.16 over 481.16 under 0.00 bill 915.27 kwh 707.05 cpu 303.01 slowest 154.8

the other houses: 42
  87b3510e   missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 425.86 slowest 127.2
  batchD     missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 437.82 slowest 132.9
  ca2af75a   missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 453.11 slowest 144.7
  ca2af75a+repair missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 436.93 slowest 133.7
  candidate  missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 445.27 slowest 138.7
  v11.2.0    missed 38.63 over 351.27 under 767.71 bill 1280.81 kwh 1149.47 cpu 925.87 slowest 399.3

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.01 over 0.00->2.54 under 0.00->0.00 bill 12.88->37.46 kwh 18.63->35.15 cpu 15.96->39.41
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->0.00 over 0.00->4.46 under 0.00->0.00 bill 11.13->26.36 kwh 15.96->23.59 cpu 24.76->49.21
  rooms T c0          cell 0                                                                   missed 0.76->0.01 over 1.36->2.04 under 0.00->0.00 bill 31.58->28.56 kwh 28.59->28.20 cpu 5.08->6.29
  water T h20         house 20                                                                 missed 0.80->1.08 over 2.47->1.50 under 0.00->0.00 bill 15.47->16.01 kwh 15.05->13.32 cpu 2.33->4.67
  water T h28         house 28                                                                 missed 0.89->1.03 over 0.00->0.00 under 0.00->0.00 bill 44.58->40.97 kwh 13.70->14.52 cpu 0.42->5.69
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.83
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.02 over 0.00->11.02 under 0.00->0.00 bill 12.88->39.12 kwh 18.63->42.93 cpu 15.96->75.21
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->0.01 over 0.00->11.29 under 0.00->0.00 bill 11.13->28.51 kwh 15.96->30.49 cpu 24.76->31.85
  rooms D minimal + pump outlet 55 C, combi, two daysminimal + pump outlet 55 C, combi, two days                              missed 16.66->0.12 over 30.71->44.31 under 0.00->0.00 bill 86.30->63.13 kwh 93.43->68.74 cpu 149.76->628.79
  rooms I 287         287 single_tank_valve/zones=False/wood=False/dhw=combi external_statio   missed 143.07->3.31 over 1.46->5.19 under 0.00->0.00 bill 30.93->44.73 kwh 27.75->33.23 cpu 8.18->18.00
  rooms S 831         831 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 216.50->106.51 over 0.00->23.31 under 0.00->0.00 bill 64.84->189.00 kwh 60.57->128.77 cpu 21.30->38.12
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->24.36 over 2.62->105.60 under 0.00->0.00 bill 41.74->190.07 kwh 40.41->132.85 cpu 16.81->60.00
  rooms S 849         849 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 198.11->2.26 over 12.31->162.23 under 0.00->0.00 bill 11.74->87.06 kwh 16.48->93.03 cpu 5.15->70.05
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->1.14 over 131.69->250.66 under 0.00->0.00 bill 9.69->65.99 kwh 13.80->65.85 cpu 1.98->109.84
  rooms T c0          cell 0                                                                   missed 0.76->0.55 over 1.36->2.03 under 0.00->0.00 bill 31.58->27.72 kwh 28.59->28.09 cpu 5.08->7.65
  water T c4          cell 4                                                                   missed 0.71->1.12 over 0.00->0.00 under 0.00->0.00 bill 31.14->27.63 kwh 28.72->27.93 cpu 4.44->8.25
  water T c8          cell 8                                                                   missed 0.74->1.17 over 0.17->0.16 under 0.00->0.00 bill 101.62->82.44 kwh 30.29->28.21 cpu 3.48->6.18
  bill  T h0          house 0                                                                  missed 0.77->0.82 over 11.45->11.45 under 0.00->0.00 bill 51.40->52.65 kwh 53.93->56.67 cpu 7.28->9.86
  water T h12         house 12                                                                 missed 1.07->19.90 over 15.81->15.69 under 0.00->0.00 bill 29.12->26.48 kwh 35.01->32.53 cpu 6.13->6.83
  water T h16         house 16                                                                 missed 0.71->4.49 over 2.73->1.47 under 0.00->0.00 bill 17.57->17.44 kwh 17.09->14.81 cpu 3.89->2.63
  water T h20         house 20                                                                 missed 0.80->0.88 over 2.47->2.45 under 0.00->0.00 bill 15.47->15.40 kwh 15.05->14.84 cpu 2.33->2.27
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->3.25
  count 16
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 503         503 two_tank_4way/zones=False/wood=False/dhw=combi tank_in_tank/buffer   missed 7.71->15.60 over 44.34->43.28 under 0.00->0.00 bill 15.77->18.41 kwh 11.51->9.73 cpu 1.30->1.91
  water I 61          61 no_valve/zones=False/wood=False/dhw=combi tank_in_tank/buffer=large   missed 1.53->7.70 over 44.34->44.34 under 0.00->0.00 bill 16.22->16.20 kwh 12.28->11.30 cpu 1.10->1.39
  water I 621         621 two_tank_4way/zones=True/wood=False/dhw=combi tank_in_tank/buffer=   missed 0.79->11.17 over 85.62->85.62 under 0.00->0.00 bill 14.67->14.76 kwh 11.33->9.57 cpu 1.25->1.54
  water T h0          house 0                                                                  missed 0.77->3.58 over 11.45->9.87 under 0.00->0.00 bill 51.40->59.02 kwh 53.93->46.07 cpu 7.28->5.99
  water T h12         house 12                                                                 missed 1.07->4.63 over 15.81->15.54 under 0.00->0.00 bill 29.12->29.30 kwh 35.01->32.23 cpu 6.13->3.99
  water T h16         house 16                                                                 missed 0.71->2.66 over 2.73->0.07 under 0.00->0.00 bill 17.57->18.52 kwh 17.09->12.35 cpu 3.89->3.17
  water T h20         house 20                                                                 missed 0.80->2.89 over 2.47->0.27 under 0.00->0.00 bill 15.47->16.74 kwh 15.05->11.16 cpu 2.33->1.90
  water T h28         house 28                                                                 missed 0.89->0.99 over 0.00->0.00 under 0.00->0.00 bill 44.58->45.21 kwh 13.70->13.64 cpu 0.42->0.65
  water T h4          house 4                                                                  missed 0.06->3.60 over 3.51->0.64 under 0.00->0.00 bill 18.97->14.93 kwh 21.46->9.88 cpu 2.22->2.99
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.86
  count 10
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 503         503 two_tank_4way/zones=False/wood=False/dhw=combi tank_in_tank/buffer   missed 7.71->15.60 over 44.34->43.28 under 0.00->0.00 bill 15.77->18.41 kwh 11.51->9.73 cpu 1.30->2.30
  water I 61          61 no_valve/zones=False/wood=False/dhw=combi tank_in_tank/buffer=large   missed 1.53->14.53 over 44.34->44.34 under 0.00->0.00 bill 16.22->16.20 kwh 12.28->10.40 cpu 1.10->1.78
  water I 621         621 two_tank_4way/zones=True/wood=False/dhw=combi tank_in_tank/buffer=   missed 0.79->11.17 over 85.62->85.62 under 0.00->0.00 bill 14.67->14.76 kwh 11.33->9.57 cpu 1.25->1.84
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->191.10 over 2.62->4.06 under 0.00->0.00 bill 41.74->42.72 kwh 40.41->41.48 cpu 16.81->9.98
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->179.12 over 131.69->133.06 under 0.00->0.00 bill 9.69->9.78 kwh 13.80->14.07 cpu 1.98->2.14
  water T h0          house 0                                                                  missed 0.77->3.58 over 11.45->9.87 under 0.00->0.00 bill 51.40->59.02 kwh 53.93->46.07 cpu 7.28->6.42
  water T h12         house 12                                                                 missed 1.07->4.63 over 15.81->15.54 under 0.00->0.00 bill 29.12->29.30 kwh 35.01->32.23 cpu 6.13->3.95
  water T h16         house 16                                                                 missed 0.71->2.66 over 2.73->0.07 under 0.00->0.00 bill 17.57->18.52 kwh 17.09->12.35 cpu 3.89->3.06
  water T h20         house 20                                                                 missed 0.80->2.89 over 2.47->0.27 under 0.00->0.00 bill 15.47->16.74 kwh 15.05->11.16 cpu 2.33->2.02
  water T h28         house 28                                                                 missed 0.89->0.99 over 0.00->0.00 under 0.00->0.00 bill 44.58->45.21 kwh 13.70->13.64 cpu 0.42->0.75
  water T h4          house 4                                                                  missed 0.06->3.60 over 3.51->0.64 under 0.00->0.00 bill 18.97->14.93 kwh 21.46->9.88 cpu 2.22->2.97
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.69
  count 12
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.90 over 0.00->0.55 under 0.00->0.00 bill 12.88->32.10 kwh 18.63->27.81 cpu 15.96->30.48
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->1.20 over 0.00->1.36 under 0.00->0.00 bill 11.13->22.06 kwh 15.96->18.76 cpu 24.76->35.79
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->191.10 over 2.62->4.06 under 0.00->0.00 bill 41.74->42.72 kwh 40.41->41.48 cpu 16.81->9.27
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->179.12 over 131.69->133.06 under 0.00->0.00 bill 9.69->9.78 kwh 13.80->14.07 cpu 1.98->2.36
  rooms T c0          cell 0                                                                   missed 0.76->0.09 over 1.36->1.45 under 0.00->0.00 bill 31.58->27.59 kwh 28.59->26.19 cpu 5.08->6.53
  water T h20         house 20                                                                 missed 0.80->1.08 over 2.47->1.50 under 0.00->0.00 bill 15.47->16.01 kwh 15.05->13.32 cpu 2.33->4.31
  water T h28         house 28                                                                 missed 0.89->1.03 over 0.00->0.00 under 0.00->0.00 bill 44.58->40.97 kwh 13.70->14.52 cpu 0.42->5.62
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->3.08
  count 8
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 42 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, away', 35.37), ('87b3510e', 'D minimal + pump outlet 55 C, combi, away', 43.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 49.06), ('87b3510e', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 49.36), ('87b3510e', 'D minimal + pump outlet 55 C, combi, two days', 229.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, two days', 231.81), ('87b3510e', 'D two tank + valve smart_write, two days', 126.73), ('87b3510e', 'D two tank + valve smart_write, two days', 127.19), ('87b3510e', 'D two tank + wood coil, two days', 91.42), ('87b3510e', 'D two tank + wood coil, two days', 101.94), ('87b3510e', 'I 287', 35.67), ('87b3510e', 'X row 33', 38.03), ('batchD', 'D minimal + pump outlet 55 C, combi, away', 73.01), ('batchD', 'D minimal + pump outlet 55 C, combi, away', 77.41), ('batchD', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 30.05), ('batchD', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 33.66), ('batchD', 'D minimal + pump outlet 55 C, combi, two days', 623.61), ('batchD', 'D minimal + pump outlet 55 C, combi, two days', 633.96), ('batchD', 'D two tank + valve smart_write, two days', 129.63), ('batchD', 'D two tank + valve smart_write, two days', 132.88), ('batchD', 'D two tank + wood coil, two days', 93.94), ('batchD', 'D two tank + wood coil, two days', 101.75), ('batchD', 'I 217', 53.84), ('batchD', 'I 217', 66.07), ('batchD', 'S 831', 37.59), ('batchD', 'S 831', 38.66), ('batchD', 'S 839', 59.02), ('batchD', 'S 839', 60.98), ('batchD', 'S 849', 66.38), ('batchD', 'S 849', 73.72), ('batchD', 'S 857', 107.91), ('batchD', 'S 857', 111.76), ('batchD', 'X row 33', 39.21), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, away', 46.59), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, away', 48.0), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 31.46), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 32.57), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, two days', 306.66), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, two days', 329.11), ('ca2af75a', 'D two tank + valve smart_write, two days', 135.97), ('ca2af75a', 'D two tank + valve smart_write, two days', 144.7), ('ca2af75a', 'D two tank + wood coil, two days', 99.75), ('ca2af75a', 'D two tank + wood coil, two days', 106.55), ('ca2af75a', 'X row 33', 37.57), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, two days', 262.3), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, two days', 274.49), ('ca2af75a+repair', 'D two tank + valve smart_write, two days', 133.22), ('ca2af75a+repair', 'D two tank + valve smart_write, two days', 133.72), ('ca2af75a+repair', 'D two tank + wood coil, two days', 98.84), ('ca2af75a+repair', 'D two tank + wood coil, two days', 105.14), ('ca2af75a+repair', 'X row 33', 36.83), ('candidate', 'D minimal + pump outlet 55 C, combi, away', 34.86), ('candidate', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 31.99), ('candidate', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 39.59), ('candidate', 'D minimal + pump outlet 55 C, combi, two days', 283.35), ('candidate', 'D minimal + pump outlet 55 C, combi, two days', 283.98), ('candidate', 'D two tank + valve smart_write, two days', 136.18), ('candidate', 'D two tank + valve smart_write, two days', 138.73), ('candidate', 'D two tank + wood coil, two days', 95.44), ('candidate', 'D two tank + wood coil, two days', 109.17), ('candidate', 'I 287', 34.14), ('candidate', 'X row 33', 37.63), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, two days', 144.68), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, two days', 154.84), ('v11.2.0', 'D two tank + valve smart_write, two days', 359.21), ('v11.2.0', 'D two tank + valve smart_write, two days', 399.29), ('v11.2.0', 'D two tank + wood coil, two days', 214.68), ('v11.2.0', 'D two tank + wood coil, two days', 219.74), ('v11.2.0', 'D two tank, grid fee', 33.52), ('v11.2.0', 'D two tank, grid fee', 43.87), ('v11.2.0', 'D two tank, power tariff', 34.06), ('v11.2.0', 'X row 33', 49.99), ('v11.2.0', 'X row 9', 37.42), ('v11.2.0', 'X row 9', 37.47)]
go.sh 0/4 ends rc 0
```

cand/table-0.txt (whole):
```
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 25
  87b3510e   missed 811.71 over 479.05 under 0.00 bill 968.02 kwh 718.94 cpu 519.81 slowest 231.8
  batchD     missed 191.61 over 915.18 under 0.00 bill 1327.56 kwh 1005.29 cpu 1216.62 slowest 634.0
  ca2af75a   missed 869.52 over 436.80 under 0.02 bill 961.39 kwh 602.28 cpu 504.10 slowest 329.1
  ca2af75a+repair missed 869.72 over 439.18 under 0.01 bill 961.28 kwh 603.20 cpu 425.12 slowest 274.5
  candidate  missed 808.95 over 472.44 under 0.00 bill 917.20 kwh 675.20 cpu 546.93 slowest 284.0
  v11.2.0    missed 1408.16 over 481.16 under 0.00 bill 915.27 kwh 707.05 cpu 303.01 slowest 154.8

the other houses: 42
  87b3510e   missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 425.86 slowest 127.2
  batchD     missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 437.82 slowest 132.9
  ca2af75a   missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 453.11 slowest 144.7
  ca2af75a+repair missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 436.93 slowest 133.7
  candidate  missed 38.63 over 351.27 under 767.76 bill 1250.03 kwh 1124.12 cpu 445.27 slowest 138.7
  v11.2.0    missed 38.63 over 351.27 under 767.71 bill 1280.81 kwh 1149.47 cpu 925.87 slowest 399.3

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.01 over 0.00->2.54 under 0.00->0.00 bill 12.88->37.46 kwh 18.63->35.15 cpu 15.96->39.41
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->0.00 over 0.00->4.46 under 0.00->0.00 bill 11.13->26.36 kwh 15.96->23.59 cpu 24.76->49.21
  rooms T c0          cell 0                                                                   missed 0.76->0.01 over 1.36->2.04 under 0.00->0.00 bill 31.58->28.56 kwh 28.59->28.20 cpu 5.08->6.29
  water T h20         house 20                                                                 missed 0.80->1.08 over 2.47->1.50 under 0.00->0.00 bill 15.47->16.01 kwh 15.05->13.32 cpu 2.33->4.67
  water T h28         house 28                                                                 missed 0.89->1.03 over 0.00->0.00 under 0.00->0.00 bill 44.58->40.97 kwh 13.70->14.52 cpu 0.42->5.69
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.83
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.02 over 0.00->11.02 under 0.00->0.00 bill 12.88->39.12 kwh 18.63->42.93 cpu 15.96->75.21
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->0.01 over 0.00->11.29 under 0.00->0.00 bill 11.13->28.51 kwh 15.96->30.49 cpu 24.76->31.85
  rooms D minimal + pump outlet 55 C, combi, two daysminimal + pump outlet 55 C, combi, two days                              missed 16.66->0.12 over 30.71->44.31 under 0.00->0.00 bill 86.30->63.13 kwh 93.43->68.74 cpu 149.76->628.79
  rooms I 287         287 single_tank_valve/zones=False/wood=False/dhw=combi external_statio   missed 143.07->3.31 over 1.46->5.19 under 0.00->0.00 bill 30.93->44.73 kwh 27.75->33.23 cpu 8.18->18.00
  rooms S 831         831 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 216.50->106.51 over 0.00->23.31 under 0.00->0.00 bill 64.84->189.00 kwh 60.57->128.77 cpu 21.30->38.12
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->24.36 over 2.62->105.60 under 0.00->0.00 bill 41.74->190.07 kwh 40.41->132.85 cpu 16.81->60.00
  rooms S 849         849 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 198.11->2.26 over 12.31->162.23 under 0.00->0.00 bill 11.74->87.06 kwh 16.48->93.03 cpu 5.15->70.05
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->1.14 over 131.69->250.66 under 0.00->0.00 bill 9.69->65.99 kwh 13.80->65.85 cpu 1.98->109.84
  rooms T c0          cell 0                                                                   missed 0.76->0.55 over 1.36->2.03 under 0.00->0.00 bill 31.58->27.72 kwh 28.59->28.09 cpu 5.08->7.65
  water T c4          cell 4                                                                   missed 0.71->1.12 over 0.00->0.00 under 0.00->0.00 bill 31.14->27.63 kwh 28.72->27.93 cpu 4.44->8.25
  water T c8          cell 8                                                                   missed 0.74->1.17 over 0.17->0.16 under 0.00->0.00 bill 101.62->82.44 kwh 30.29->28.21 cpu 3.48->6.18
  bill  T h0          house 0                                                                  missed 0.77->0.82 over 11.45->11.45 under 0.00->0.00 bill 51.40->52.65 kwh 53.93->56.67 cpu 7.28->9.86
  water T h12         house 12                                                                 missed 1.07->19.90 over 15.81->15.69 under 0.00->0.00 bill 29.12->26.48 kwh 35.01->32.53 cpu 6.13->6.83
  water T h16         house 16                                                                 missed 0.71->4.49 over 2.73->1.47 under 0.00->0.00 bill 17.57->17.44 kwh 17.09->14.81 cpu 3.89->2.63
  water T h20         house 20                                                                 missed 0.80->0.88 over 2.47->2.45 under 0.00->0.00 bill 15.47->15.40 kwh 15.05->14.84 cpu 2.33->2.27
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->3.25
  count 16
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 503         503 two_tank_4way/zones=False/wood=False/dhw=combi tank_in_tank/buffer   missed 7.71->15.60 over 44.34->43.28 under 0.00->0.00 bill 15.77->18.41 kwh 11.51->9.73 cpu 1.30->1.91
  water I 61          61 no_valve/zones=False/wood=False/dhw=combi tank_in_tank/buffer=large   missed 1.53->7.70 over 44.34->44.34 under 0.00->0.00 bill 16.22->16.20 kwh 12.28->11.30 cpu 1.10->1.39
  water I 621         621 two_tank_4way/zones=True/wood=False/dhw=combi tank_in_tank/buffer=   missed 0.79->11.17 over 85.62->85.62 under 0.00->0.00 bill 14.67->14.76 kwh 11.33->9.57 cpu 1.25->1.54
  water T h0          house 0                                                                  missed 0.77->3.58 over 11.45->9.87 under 0.00->0.00 bill 51.40->59.02 kwh 53.93->46.07 cpu 7.28->5.99
  water T h12         house 12                                                                 missed 1.07->4.63 over 15.81->15.54 under 0.00->0.00 bill 29.12->29.30 kwh 35.01->32.23 cpu 6.13->3.99
  water T h16         house 16                                                                 missed 0.71->2.66 over 2.73->0.07 under 0.00->0.00 bill 17.57->18.52 kwh 17.09->12.35 cpu 3.89->3.17
  water T h20         house 20                                                                 missed 0.80->2.89 over 2.47->0.27 under 0.00->0.00 bill 15.47->16.74 kwh 15.05->11.16 cpu 2.33->1.90
  water T h28         house 28                                                                 missed 0.89->0.99 over 0.00->0.00 under 0.00->0.00 bill 44.58->45.21 kwh 13.70->13.64 cpu 0.42->0.65
  water T h4          house 4                                                                  missed 0.06->3.60 over 3.51->0.64 under 0.00->0.00 bill 18.97->14.93 kwh 21.46->9.88 cpu 2.22->2.99
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.86
  count 10
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water I 503         503 two_tank_4way/zones=False/wood=False/dhw=combi tank_in_tank/buffer   missed 7.71->15.60 over 44.34->43.28 under 0.00->0.00 bill 15.77->18.41 kwh 11.51->9.73 cpu 1.30->2.30
  water I 61          61 no_valve/zones=False/wood=False/dhw=combi tank_in_tank/buffer=large   missed 1.53->14.53 over 44.34->44.34 under 0.00->0.00 bill 16.22->16.20 kwh 12.28->10.40 cpu 1.10->1.78
  water I 621         621 two_tank_4way/zones=True/wood=False/dhw=combi tank_in_tank/buffer=   missed 0.79->11.17 over 85.62->85.62 under 0.00->0.00 bill 14.67->14.76 kwh 11.33->9.57 cpu 1.25->1.84
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->191.10 over 2.62->4.06 under 0.00->0.00 bill 41.74->42.72 kwh 40.41->41.48 cpu 16.81->9.98
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->179.12 over 131.69->133.06 under 0.00->0.00 bill 9.69->9.78 kwh 13.80->14.07 cpu 1.98->2.14
  water T h0          house 0                                                                  missed 0.77->3.58 over 11.45->9.87 under 0.00->0.00 bill 51.40->59.02 kwh 53.93->46.07 cpu 7.28->6.42
  water T h12         house 12                                                                 missed 1.07->4.63 over 15.81->15.54 under 0.00->0.00 bill 29.12->29.30 kwh 35.01->32.23 cpu 6.13->3.95
  water T h16         house 16                                                                 missed 0.71->2.66 over 2.73->0.07 under 0.00->0.00 bill 17.57->18.52 kwh 17.09->12.35 cpu 3.89->3.06
  water T h20         house 20                                                                 missed 0.80->2.89 over 2.47->0.27 under 0.00->0.00 bill 15.47->16.74 kwh 15.05->11.16 cpu 2.33->2.02
  water T h28         house 28                                                                 missed 0.89->0.99 over 0.00->0.00 under 0.00->0.00 bill 44.58->45.21 kwh 13.70->13.64 cpu 0.42->0.75
  water T h4          house 4                                                                  missed 0.06->3.60 over 3.51->0.64 under 0.00->0.00 bill 18.97->14.93 kwh 21.46->9.88 cpu 2.22->2.97
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->2.69
  count 12
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  rooms D minimal + pump outlet 55 C, combi, awayminimal + pump outlet 55 C, combi, away                                  missed 212.15->0.90 over 0.00->0.55 under 0.00->0.00 bill 12.88->32.10 kwh 18.63->27.81 cpu 15.96->30.48
  rooms D minimal + pump outlet 55 C, combi, learned tight, pump betterminimal + pump outlet 55 C, combi, learned tight, pump better            missed 196.50->1.20 over 0.00->1.36 under 0.00->0.00 bill 11.13->22.06 kwh 15.96->18.76 cpu 24.76->35.79
  rooms S 839         839 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 195.44->191.10 over 2.62->4.06 under 0.00->0.00 bill 41.74->42.72 kwh 40.41->41.48 cpu 16.81->9.27
  rooms S 857         857 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 180.88->179.12 over 131.69->133.06 under 0.00->0.00 bill 9.69->9.78 kwh 13.80->14.07 cpu 1.98->2.36
  rooms T c0          cell 0                                                                   missed 0.76->0.09 over 1.36->1.45 under 0.00->0.00 bill 31.58->27.59 kwh 28.59->26.19 cpu 5.08->6.53
  water T h20         house 20                                                                 missed 0.80->1.08 over 2.47->1.50 under 0.00->0.00 bill 15.47->16.01 kwh 15.05->13.32 cpu 2.33->4.31
  water T h28         house 28                                                                 missed 0.89->1.03 over 0.00->0.00 under 0.00->0.00 bill 44.58->40.97 kwh 13.70->14.52 cpu 0.42->5.62
  bill  X row 5       row 5                                                                    missed 1.34->1.34 over 0.00->0.00 under 0.00->0.00 bill 12.33->12.46 kwh 10.13->10.25 cpu 3.30->3.08
  count 8
  houses without a combi store whose plan is v11.2.0's to the bit: 21 of 42

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 42 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, away', 35.37), ('87b3510e', 'D minimal + pump outlet 55 C, combi, away', 43.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 49.06), ('87b3510e', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 49.36), ('87b3510e', 'D minimal + pump outlet 55 C, combi, two days', 229.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, two days', 231.81), ('87b3510e', 'D two tank + valve smart_write, two days', 126.73), ('87b3510e', 'D two tank + valve smart_write, two days', 127.19), ('87b3510e', 'D two tank + wood coil, two days', 91.42), ('87b3510e', 'D two tank + wood coil, two days', 101.94), ('87b3510e', 'I 287', 35.67), ('87b3510e', 'X row 33', 38.03), ('batchD', 'D minimal + pump outlet 55 C, combi, away', 73.01), ('batchD', 'D minimal + pump outlet 55 C, combi, away', 77.41), ('batchD', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 30.05), ('batchD', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 33.66), ('batchD', 'D minimal + pump outlet 55 C, combi, two days', 623.61), ('batchD', 'D minimal + pump outlet 55 C, combi, two days', 633.96), ('batchD', 'D two tank + valve smart_write, two days', 129.63), ('batchD', 'D two tank + valve smart_write, two days', 132.88), ('batchD', 'D two tank + wood coil, two days', 93.94), ('batchD', 'D two tank + wood coil, two days', 101.75), ('batchD', 'I 217', 53.84), ('batchD', 'I 217', 66.07), ('batchD', 'S 831', 37.59), ('batchD', 'S 831', 38.66), ('batchD', 'S 839', 59.02), ('batchD', 'S 839', 60.98), ('batchD', 'S 849', 66.38), ('batchD', 'S 849', 73.72), ('batchD', 'S 857', 107.91), ('batchD', 'S 857', 111.76), ('batchD', 'X row 33', 39.21), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, away', 46.59), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, away', 48.0), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 31.46), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 32.57), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, two days', 306.66), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, two days', 329.11), ('ca2af75a', 'D two tank + valve smart_write, two days', 135.97), ('ca2af75a', 'D two tank + valve smart_write, two days', 144.7), ('ca2af75a', 'D two tank + wood coil, two days', 99.75), ('ca2af75a', 'D two tank + wood coil, two days', 106.55), ('ca2af75a', 'X row 33', 37.57), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, two days', 262.3), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, two days', 274.49), ('ca2af75a+repair', 'D two tank + valve smart_write, two days', 133.22), ('ca2af75a+repair', 'D two tank + valve smart_write, two days', 133.72), ('ca2af75a+repair', 'D two tank + wood coil, two days', 98.84), ('ca2af75a+repair', 'D two tank + wood coil, two days', 105.14), ('ca2af75a+repair', 'X row 33', 36.83), ('candidate', 'D minimal + pump outlet 55 C, combi, away', 34.86), ('candidate', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 31.99), ('candidate', 'D minimal + pump outlet 55 C, combi, learned tight, pump better', 39.59), ('candidate', 'D minimal + pump outlet 55 C, combi, two days', 283.35), ('candidate', 'D minimal + pump outlet 55 C, combi, two days', 283.98), ('candidate', 'D two tank + valve smart_write, two days', 136.18), ('candidate', 'D two tank + valve smart_write, two days', 138.73), ('candidate', 'D two tank + wood coil, two days', 95.44), ('candidate', 'D two tank + wood coil, two days', 109.17), ('candidate', 'I 287', 34.14), ('candidate', 'X row 33', 37.63), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, two days', 144.68), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, two days', 154.84), ('v11.2.0', 'D two tank + valve smart_write, two days', 359.21), ('v11.2.0', 'D two tank + valve smart_write, two days', 399.29), ('v11.2.0', 'D two tank + wood coil, two days', 214.68), ('v11.2.0', 'D two tank + wood coil, two days', 219.74), ('v11.2.0', 'D two tank, grid fee', 33.52), ('v11.2.0', 'D two tank, grid fee', 43.87), ('v11.2.0', 'D two tank, power tariff', 34.06), ('v11.2.0', 'X row 33', 49.99), ('v11.2.0', 'X row 9', 37.42), ('v11.2.0', 'X row 9', 37.47)]
```
