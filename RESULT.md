VERDICT: PASS

Decision: whether D2 takes the candidate or the late repair.
command: bash cand/go.sh 2/4 (run detached; command rc=0)
head(candidate)=270a5ff064f180664d48b41365ca7895a426ceb7; job ref=b9597309432dbeeae4914ccdf1fdac1ddd741022
processor: Intel(R) Xeon(R) Processor @ 2.10GHz
python: Python 3.14.7
numpy: 2.5.5

Console text (whole):
```
== fetch refs
rc=0
== py
Python 3.14.7
pip rc=0
== worktree
rc=0
model name	: Intel(R) Xeon(R) Processor @ 2.10GHz
model name	: Intel(R) Xeon(R) Processor @ 2.10GHz
1
candidate done 11:14
ca2af75a+repair done 11:15
ca2af75a done 11:15
v11.2.0 done 11:18
87b3510e done 11:31
batchD done 11:36
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 20
  87b3510e   missed 428.16 over 148.93 under 0.00 bill 1181.74 kwh 672.75 cpu 116.57 slowest 20.9
  batchD     missed 72.47 over 399.56 under 0.00 bill 1423.46 kwh 859.92 cpu 268.70 slowest 73.8
  ca2af75a   missed 462.89 over 126.08 under 0.02 bill 1170.60 kwh 587.14 cpu 129.51 slowest 25.6
  ca2af75a+repair missed 463.26 over 127.35 under 0.01 bill 1170.94 kwh 587.68 cpu 125.75 slowest 21.5
  candidate  missed 429.37 over 150.61 under 0.00 bill 1119.74 kwh 648.59 cpu 108.31 slowest 17.2
  v11.2.0    missed 1112.79 over 159.01 under 0.00 bill 1038.99 kwh 634.45 cpu 88.66 slowest 32.8

the other houses: 47
  87b3510e   missed 35.46 over 396.20 under 99.28 bill 1329.23 kwh 1150.74 cpu 194.74 slowest 64.4
  batchD     missed 35.46 over 396.20 under 99.28 bill 1329.23 kwh 1150.74 cpu 195.57 slowest 63.7
  ca2af75a   missed 35.46 over 396.20 under 99.28 bill 1329.23 kwh 1150.74 cpu 189.08 slowest 60.4
  ca2af75a+repair missed 35.46 over 396.20 under 99.28 bill 1329.23 kwh 1150.74 cpu 189.33 slowest 61.5
  candidate  missed 35.46 over 396.20 under 99.28 bill 1329.23 kwh 1150.74 cpu 185.90 slowest 63.2
  v11.2.0    missed 35.33 over 396.14 under 97.87 bill 1355.19 kwh 1183.35 cpu 322.88 slowest 136.2

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  bill  D two tank + tanks 3000/3000/1500 L, two daystwo tank + tanks 3000/3000/1500 L, two days                              missed 0.03->0.03 over 0.00->0.00 under 0.00->0.00 bill 36.64->43.33 kwh 52.33->56.40 cpu 19.54->11.73
  rooms R real winter_mildreal install, two tanks, wood coil, winter_mild                          missed 0.65->0.76 over 2.45->2.51 under 0.10->1.50 bill 17.90->12.72 kwh 15.16->10.36 cpu 25.66->22.38
  water T h14         house 14                                                                 missed 0.39->0.72 over 3.50->0.76 under 0.00->0.00 bill 28.70->13.16 kwh 23.92->10.96 cpu 2.62->2.61
  water T h22         house 22                                                                 missed 0.43->1.30 over 2.46->0.36 under 0.00->0.00 bill 31.82->14.30 kwh 29.24->12.19 cpu 2.53->3.33
  rooms T h30         house 30                                                                 missed 64.14->0.00 over 5.49->7.24 under 0.00->0.00 bill 290.36->318.88 kwh 63.24->68.10 cpu 25.66->6.92
  count 5
  houses without a combi store whose plan is v11.2.0's to the bit: 28 of 47

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  bill  D two tank + tanks 3000/3000/1500 L, two daystwo tank + tanks 3000/3000/1500 L, two days                              missed 0.03->0.03 over 0.00->0.00 under 0.00->0.00 bill 36.64->43.33 kwh 52.33->56.40 cpu 19.54->11.68
  rooms I 173         173 no_valve/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large   missed 5.98->0.10 over 3.34->7.02 under 0.00->0.00 bill 28.29->35.69 kwh 21.49->26.34 cpu 0.79->10.19
  rooms R real winter_mildreal install, two tanks, wood coil, winter_mild                          missed 0.65->0.76 over 2.45->2.51 under 0.10->1.50 bill 17.90->12.72 kwh 15.16->10.36 cpu 25.66->22.30
  rooms S 845         845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 192.81->15.57 over 29.31->139.72 under 0.00->0.00 bill 28.17->127.04 kwh 25.11->94.09 cpu 4.64->19.14
  rooms S 853         853 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 184.49->2.71 over 37.65->158.92 under 0.00->0.00 bill 24.99->121.06 kwh 22.34->91.14 cpu 1.04->20.42
  water T c10         cell 10                                                                  missed 2.83->3.96 over 1.51->1.55 under 0.00->0.00 bill 26.02->25.96 kwh 25.10->24.70 cpu 1.80->1.59
  water T c14         cell 14                                                                  missed 3.19->3.58 over 0.00->0.00 under 0.00->0.00 bill 25.80->25.75 kwh 25.26->25.11 cpu 1.57->1.57
  water T c6          cell 6                                                                   missed 0.74->1.43 over 1.40->1.39 under 0.00->0.00 bill 101.60->82.35 kwh 30.04->28.16 cpu 1.61->3.49
  water T h10         house 10                                                                 missed 1.21->2.33 over 1.22->1.23 under 0.00->0.00 bill 32.93->31.74 kwh 27.44->26.45 cpu 2.62->3.33
  rooms T h18         house 18                                                                 missed 16.84->1.31 over 11.48->14.15 under 0.00->0.00 bill 41.32->50.57 kwh 44.90->46.60 cpu 6.86->10.88
  water T h2          house 2                                                                  missed 0.66->1.53 over 0.00->0.00 under 0.00->0.00 bill 31.90->29.98 kwh 30.33->30.57 cpu 1.93->4.37
  rooms T h30         house 30                                                                 missed 64.14->0.52 over 5.49->7.24 under 0.00->0.00 bill 290.36->300.30 kwh 63.24->64.67 cpu 25.66->20.45
  count 12
  houses without a combi store whose plan is v11.2.0's to the bit: 28 of 47

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  bill  D two tank + tanks 3000/3000/1500 L, two daystwo tank + tanks 3000/3000/1500 L, two days                              missed 0.03->0.03 over 0.00->0.00 under 0.00->0.00 bill 36.64->43.33 kwh 52.33->56.40 cpu 19.54->11.12
  water I 173         173 no_valve/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large   missed 5.98->12.24 over 3.34->0.00 under 0.00->0.00 bill 28.29->27.72 kwh 21.49->17.59 cpu 0.79->2.14
  water I 297         297 single_tank_valve/zones=False/wood=False/dhw=combi custom/buffer=p   missed 7.96->15.60 over 44.34->43.28 under 0.00->0.00 bill 10.87->11.14 kwh 11.33->9.73 cpu 0.70->0.95
  rooms R real winter_mildreal install, two tanks, wood coil, winter_mild                          missed 0.65->0.76 over 2.45->2.51 under 0.10->1.50 bill 17.90->12.72 kwh 15.16->10.36 cpu 25.66->21.74
  water T h14         house 14                                                                 missed 0.39->2.52 over 3.50->0.64 under 0.00->0.00 bill 28.70->11.96 kwh 23.92->9.97 cpu 2.62->8.96
  water T h22         house 22                                                                 missed 0.43->2.91 over 2.46->0.07 under 0.00->0.00 bill 31.82->14.97 kwh 29.24->10.69 cpu 2.53->4.08
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 28 of 47

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  bill  D two tank + tanks 3000/3000/1500 L, two daystwo tank + tanks 3000/3000/1500 L, two days                              missed 0.03->0.03 over 0.00->0.00 under 0.00->0.00 bill 36.64->43.33 kwh 52.33->56.40 cpu 19.54->11.61
  water I 173         173 no_valve/zones=True/wood=False/dhw=combi tank_in_tank/buffer=large   missed 5.98->12.24 over 3.34->0.00 under 0.00->0.00 bill 28.29->27.72 kwh 21.49->17.59 cpu 0.79->2.23
  water I 297         297 single_tank_valve/zones=False/wood=False/dhw=combi custom/buffer=p   missed 7.96->15.60 over 44.34->43.28 under 0.00->0.00 bill 10.87->11.14 kwh 11.33->9.73 cpu 0.70->1.11
  rooms R real winter_mildreal install, two tanks, wood coil, winter_mild                          missed 0.65->0.76 over 2.45->2.51 under 0.10->1.50 bill 17.90->12.72 kwh 15.16->10.36 cpu 25.66->21.87
  rooms S 845         845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 192.81->193.26 over 29.31->29.87 under 0.00->0.00 bill 28.17->28.21 kwh 25.11->25.19 cpu 4.64->2.63
  rooms S 853         853 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 184.49->184.68 over 37.65->38.35 under 0.00->0.00 bill 24.99->25.04 kwh 22.34->22.39 cpu 1.04->1.00
  water T h14         house 14                                                                 missed 0.39->2.52 over 3.50->0.64 under 0.00->0.00 bill 28.70->11.96 kwh 23.92->9.97 cpu 2.62->6.45
  water T h22         house 22                                                                 missed 0.43->2.91 over 2.46->0.07 under 0.00->0.00 bill 31.82->14.97 kwh 29.24->10.69 cpu 2.53->4.25
  count 8
  houses without a combi store whose plan is v11.2.0's to the bit: 28 of 47

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  bill  D two tank + tanks 3000/3000/1500 L, two daystwo tank + tanks 3000/3000/1500 L, two days                              missed 0.03->0.03 over 0.00->0.00 under 0.00->0.00 bill 36.64->43.33 kwh 52.33->56.40 cpu 19.54->10.63
  rooms R real winter_mildreal install, two tanks, wood coil, winter_mild                          missed 0.65->0.76 over 2.45->2.51 under 0.10->1.50 bill 17.90->12.72 kwh 15.16->10.36 cpu 25.66->22.13
  rooms S 845         845 valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_ta   missed 192.81->193.26 over 29.31->29.87 under 0.00->0.00 bill 28.17->28.21 kwh 25.11->25.19 cpu 4.64->2.70
  rooms S 853         853 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 184.49->184.68 over 37.65->38.35 under 0.00->0.00 bill 24.99->25.04 kwh 22.34->22.39 cpu 1.04->1.02
  water T h22         house 22                                                                 missed 0.43->1.88 over 2.46->0.21 under 0.00->0.00 bill 31.82->15.35 kwh 29.24->11.55 cpu 2.53->2.37
  rooms T h30         house 30                                                                 missed 64.14->0.11 over 5.49->6.35 under 0.00->0.00 bill 290.36->283.84 kwh 63.24->61.79 cpu 25.66->6.32
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 28 of 47

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 47 []

over 30 s: [('87b3510e', 'D two tank, two days', 63.61), ('87b3510e', 'D two tank, two days', 64.38), ('batchD', 'D minimal + pump outlet 55 C, combi, grid fee', 59.34), ('batchD', 'D minimal + pump outlet 55 C, combi, grid fee', 73.8), ('batchD', 'D minimal + pump outlet 55 C, combi, power tariff', 44.48), ('batchD', 'D minimal + pump outlet 55 C, combi, power tariff', 59.24), ('batchD', 'D two tank, two days', 63.64), ('batchD', 'D two tank, two days', 63.68), ('ca2af75a', 'D two tank, two days', 59.91), ('ca2af75a', 'D two tank, two days', 60.42), ('ca2af75a+repair', 'D two tank, two days', 59.88), ('ca2af75a+repair', 'D two tank, two days', 61.55), ('candidate', 'D two tank, two days', 58.66), ('candidate', 'D two tank, two days', 63.25), ('v11.2.0', 'D two tank, two days', 135.66), ('v11.2.0', 'D two tank, two days', 136.2), ('v11.2.0', 'R real winter_mild', 32.35), ('v11.2.0', 'T h30', 32.79)]
go.sh 2/4 ends rc 0
```
