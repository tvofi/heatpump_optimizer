VERDICT: PASS

Decision: whether D2 takes the candidate or the late repair.
command: bash cand/go.sh 3/4 (run detached; command rc=0)
head(candidate)=270a5ff064f180664d48b41365ca7895a426ceb7; job ref=b9597309432dbeeae4914ccdf1fdac1ddd741022
processor: Intel(R) Xeon(R) CPU @ 2.00GHz
python: Python 3.14.7
numpy: 2.5.5

cand/table-3.txt (whole):
```
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 22
  87b3510e   missed 840.55 over 138.47 under 0.00 bill 1649.45 kwh 960.14 cpu 309.26 slowest 56.1
  batchD     missed 295.80 over 531.50 under 0.00 bill 2064.66 kwh 1249.49 cpu 801.09 slowest 147.3
  ca2af75a   missed 839.18 over 125.13 under 0.01 bill 1607.42 kwh 884.71 cpu 347.22 slowest 73.0
  ca2af75a+repair missed 831.75 over 127.97 under 0.01 bill 1608.94 kwh 887.41 cpu 361.44 slowest 74.9
  candidate  missed 865.81 over 138.11 under 0.00 bill 1566.98 kwh 926.88 cpu 278.79 slowest 46.8
  v11.2.0    missed 1441.71 over 144.10 under 0.00 bill 1437.55 kwh 859.49 cpu 244.88 slowest 66.4

the other houses: 45
  87b3510e   missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 334.49 slowest 60.1
  batchD     missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 337.79 slowest 60.2
  ca2af75a   missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 333.84 slowest 59.6
  ca2af75a+repair missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 333.67 slowest 61.1
  candidate  missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 326.31 slowest 58.9
  v11.2.0    missed 37.31 over 396.95 under 455.02 bill 2618.86 kwh 1450.55 cpu 645.70 slowest 96.7

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->18.32
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->20.49
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->8.26 over 85.62->85.62 under 0.00->0.00 bill 9.74->9.64 kwh 10.44->10.29 cpu 2.21->17.95
  rooms T h15         house 15                                                                 missed 48.73->0.00 over 6.24->7.11 under 0.00->0.00 bill 233.35->226.83 kwh 49.51->49.96 cpu 39.09->13.84
  water T h19         house 19                                                                 missed 0.55->0.91 over 0.59->0.13 under 0.00->0.00 bill 26.24->19.79 kwh 27.37->17.72 cpu 4.77->6.47
  count 5
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.85
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->20.16
  rooms I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->4.51 over 1.90->2.06 under 0.00->0.00 bill 29.94->30.31 kwh 22.64->23.16 cpu 3.00->3.24
  rooms I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->0.03 over 3.30->7.02 under 0.00->0.00 bill 23.64->29.21 kwh 16.68->20.63 cpu 2.49->10.12
  rooms S 837         837 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 187.22->23.53 over 4.81->104.78 under 0.00->0.00 bill 53.20->174.87 kwh 45.99->129.35 cpu 10.59->39.53
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->15.96 over 7.46->139.35 under 0.00->0.00 bill 23.45->143.10 kwh 22.45->98.77 cpu 10.56->83.72
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->2.08 over 13.53->162.51 under 0.00->0.00 bill 18.82->133.29 kwh 17.19->93.08 cpu 5.87->72.51
  water T c11         cell 11                                                                  missed 2.68->4.78 over 1.27->1.38 under 0.00->0.00 bill 25.88->25.60 kwh 25.37->24.85 cpu 2.67->3.63
  water T c3          cell 3                                                                   missed 0.73->1.02 over 0.11->0.16 under 0.00->0.00 bill 31.24->27.67 kwh 28.86->28.02 cpu 4.95->7.58
  rooms T h15         house 15                                                                 missed 48.73->0.14 over 6.24->8.78 under 0.00->0.00 bill 233.35->237.17 kwh 49.51->50.35 cpu 39.09->28.55
  water T h19         house 19                                                                 missed 0.55->1.10 over 0.59->0.59 under 0.00->0.00 bill 26.24->20.69 kwh 27.37->20.99 cpu 4.77->10.73
  water T h23         house 23                                                                 missed 0.55->1.44 over 2.32->2.32 under 0.00->0.00 bill 36.69->25.12 kwh 30.58->20.93 cpu 2.25->3.91
  count 12
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.96
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.47
  water I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->11.08 over 1.90->0.00 under 0.00->0.00 bill 29.94->30.29 kwh 22.64->19.10 cpu 3.00->4.95
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->19.10 over 85.62->82.76 under 0.00->0.00 bill 9.74->9.97 kwh 10.44->8.66 cpu 2.21->2.73
  water I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->9.61 over 3.30->0.95 under 0.00->0.00 bill 23.64->24.20 kwh 16.68->15.00 cpu 2.49->2.62
  water T h11         house 11                                                                 missed 0.72->0.98 over 1.78->1.74 under 0.00->0.00 bill 26.79->21.34 kwh 22.33->17.79 cpu 2.74->1.71
  water T h19         house 19                                                                 missed 0.55->1.61 over 0.59->0.00 under 0.00->0.00 bill 26.24->22.34 kwh 27.37->14.89 cpu 4.77->13.27
  water T h23         house 23                                                                 missed 0.55->0.63 over 2.32->2.32 under 0.00->0.00 bill 36.69->23.28 kwh 30.58->19.40 cpu 2.25->1.58
  water T h27         house 27                                                                 missed 1.29->2.62 over 11.80->11.80 under 0.00->0.00 bill 73.34->61.38 kwh 57.40->43.91 cpu 9.95->28.34
  count 9
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.72
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.85
  water I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->11.08 over 1.90->0.00 under 0.00->0.00 bill 29.94->30.29 kwh 22.64->19.10 cpu 3.00->5.79
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->19.10 over 85.62->82.76 under 0.00->0.00 bill 9.74->9.97 kwh 10.44->8.66 cpu 2.21->3.06
  water I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->9.61 over 3.30->0.95 under 0.00->0.00 bill 23.64->24.20 kwh 16.68->15.00 cpu 2.49->2.72
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->206.81 over 7.46->8.17 under 0.00->0.00 bill 23.45->23.37 kwh 22.45->22.55 cpu 10.56->8.71
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->199.91 over 13.53->14.35 under 0.00->0.00 bill 18.82->19.13 kwh 17.19->17.40 cpu 5.87->3.39
  water T h11         house 11                                                                 missed 0.72->0.98 over 1.78->1.74 under 0.00->0.00 bill 26.79->21.34 kwh 22.33->17.79 cpu 2.74->1.73
  water T h19         house 19                                                                 missed 0.55->1.61 over 0.59->0.00 under 0.00->0.00 bill 26.24->22.34 kwh 27.37->14.89 cpu 4.77->13.12
  water T h23         house 23                                                                 missed 0.55->0.63 over 2.32->2.32 under 0.00->0.00 bill 36.69->23.28 kwh 30.58->19.40 cpu 2.25->1.75
  water T h27         house 27                                                                 missed 1.29->2.62 over 11.80->11.80 under 0.00->0.00 bill 73.34->61.38 kwh 57.40->43.91 cpu 9.95->35.30
  count 11
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.62
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.42
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->8.40 over 85.62->85.62 under 0.00->0.00 bill 9.74->9.64 kwh 10.44->10.30 cpu 2.21->17.73
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->206.81 over 7.46->8.17 under 0.00->0.00 bill 23.45->23.37 kwh 22.45->22.55 cpu 10.56->8.24
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->199.91 over 13.53->14.35 under 0.00->0.00 bill 18.82->19.13 kwh 17.19->17.40 cpu 5.87->3.36
  water T h19         house 19                                                                 missed 0.55->2.14 over 0.59->0.08 under 0.00->0.00 bill 26.24->19.38 kwh 27.37->16.76 cpu 4.77->5.50
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 45 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, pins', 54.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, pins', 56.07), ('87b3510e', 'D two tank + valve smart_write, pins', 30.46), ('87b3510e', 'D two tank + valve smart_write, pins', 34.2), ('87b3510e', 'D two tank + wood coil, pins', 37.86), ('87b3510e', 'D two tank + wood coil, pins', 41.03), ('87b3510e', 'I 231', 44.35), ('87b3510e', 'I 231', 45.24), ('87b3510e', 'X row 20', 59.77), ('87b3510e', 'X row 20', 60.09), ('batchD', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 54.94), ('batchD', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 56.12), ('batchD', 'D minimal + pump outlet 55 C, combi, own solar', 134.96), ('batchD', 'D minimal + pump outlet 55 C, combi, own solar', 146.89), ('batchD', 'D minimal + pump outlet 55 C, combi, pins', 144.5), ('batchD', 'D minimal + pump outlet 55 C, combi, pins', 147.3), ('batchD', 'D two tank + valve smart_write, pins', 31.65), ('batchD', 'D two tank + valve smart_write, pins', 34.91), ('batchD', 'D two tank + wood coil, pins', 39.64), ('batchD', 'D two tank + wood coil, pins', 41.48), ('batchD', 'I 177', 32.04), ('batchD', 'I 231', 82.12), ('batchD', 'I 231', 93.25), ('batchD', 'S 837', 38.37), ('batchD', 'S 837', 40.7), ('batchD', 'S 847', 49.69), ('batchD', 'S 847', 117.74), ('batchD', 'S 855', 56.81), ('batchD', 'S 855', 88.21), ('batchD', 'T h15', 39.49), ('batchD', 'T h3', 31.76), ('batchD', 'T h3', 34.91), ('batchD', 'X row 20', 58.23), ('batchD', 'X row 20', 60.2), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 37.71), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 38.09), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, own solar', 70.76), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, own solar', 73.03), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, pins', 47.99), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, pins', 49.31), ('ca2af75a', 'D two tank + valve smart_write, pins', 31.32), ('ca2af75a', 'D two tank + valve smart_write, pins', 33.52), ('ca2af75a', 'D two tank + wood coil, pins', 36.89), ('ca2af75a', 'D two tank + wood coil, pins', 40.56), ('ca2af75a', 'I 231', 33.14), ('ca2af75a', 'I 231', 70.72), ('ca2af75a', 'X row 20', 59.33), ('ca2af75a', 'X row 20', 59.6), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 32.52), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 34.18), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, own solar', 56.55), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, own solar', 58.7), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, pins', 49.82), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, pins', 56.2), ('ca2af75a+repair', 'D two tank + valve smart_write, pins', 32.45), ('ca2af75a+repair', 'D two tank + valve smart_write, pins', 34.19), ('ca2af75a+repair', 'D two tank + wood coil, pins', 37.74), ('ca2af75a+repair', 'D two tank + wood coil, pins', 40.33), ('ca2af75a+repair', 'I 231', 38.5), ('ca2af75a+repair', 'I 231', 74.88), ('ca2af75a+repair', 'T h27', 31.89), ('ca2af75a+repair', 'T h27', 38.7), ('ca2af75a+repair', 'T h3', 31.97), ('ca2af75a+repair', 'X row 20', 58.95), ('ca2af75a+repair', 'X row 20', 61.14), ('candidate', 'D minimal + pump outlet 55 C, combi, pins', 30.4), ('candidate', 'D two tank + valve smart_write, pins', 31.73), ('candidate', 'D two tank + wood coil, pins', 36.97), ('candidate', 'D two tank + wood coil, pins', 40.49), ('candidate', 'I 231', 45.79), ('candidate', 'I 231', 46.8), ('candidate', 'X row 20', 58.6), ('candidate', 'X row 20', 58.87), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, own solar', 30.95), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, own solar', 34.04), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, pins', 33.2), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, pins', 33.9), ('v11.2.0', 'D two tank + valve smart_write, learned leaky, pump worse', 68.86), ('v11.2.0', 'D two tank + valve smart_write, learned leaky, pump worse', 73.02), ('v11.2.0', 'D two tank + valve smart_write, own solar', 73.85), ('v11.2.0', 'D two tank + valve smart_write, own solar', 81.04), ('v11.2.0', 'D two tank + valve smart_write, pins', 58.25), ('v11.2.0', 'D two tank + valve smart_write, pins', 58.77), ('v11.2.0', 'D two tank + wood coil, learned leaky, pump worse', 33.34), ('v11.2.0', 'D two tank + wood coil, learned leaky, pump worse', 39.55), ('v11.2.0', 'D two tank + wood coil, own solar', 32.28), ('v11.2.0', 'D two tank + wood coil, own solar', 36.72), ('v11.2.0', 'D two tank + wood coil, pins', 55.22), ('v11.2.0', 'D two tank + wood coil, pins', 60.38), ('v11.2.0', 'I 231', 32.81), ('v11.2.0', 'I 231', 36.22), ('v11.2.0', 'T h15', 66.39), ('v11.2.0', 'X row 20', 95.82), ('v11.2.0', 'X row 20', 96.67), ('v11.2.0', 'X row 8', 35.35), ('v11.2.0', 'X row 8', 43.79)]
```

Console text (whole):
```
model name	: Intel(R) Xeon(R) CPU @ 2.00GHz
1
candidate done 13:01
ca2af75a done 13:03
ca2af75a+repair done 13:04
v11.2.0 done 13:11
87b3510e done 13:36
batchD done 13:57
not solved: []
houses 67 missing arms: []

houses with one store for rooms and taps: 22
  87b3510e   missed 840.55 over 138.47 under 0.00 bill 1649.45 kwh 960.14 cpu 309.26 slowest 56.1
  batchD     missed 295.80 over 531.50 under 0.00 bill 2064.66 kwh 1249.49 cpu 801.09 slowest 147.3
  ca2af75a   missed 839.18 over 125.13 under 0.01 bill 1607.42 kwh 884.71 cpu 347.22 slowest 73.0
  ca2af75a+repair missed 831.75 over 127.97 under 0.01 bill 1608.94 kwh 887.41 cpu 361.44 slowest 74.9
  candidate  missed 865.81 over 138.11 under 0.00 bill 1566.98 kwh 926.88 cpu 278.79 slowest 46.8
  v11.2.0    missed 1441.71 over 144.10 under 0.00 bill 1437.55 kwh 859.49 cpu 244.88 slowest 66.4

the other houses: 45
  87b3510e   missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 334.49 slowest 60.1
  batchD     missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 337.79 slowest 60.2
  ca2af75a   missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 333.84 slowest 59.6
  ca2af75a+repair missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 333.67 slowest 61.1
  candidate  missed 37.52 over 396.95 under 455.05 bill 2534.61 kwh 1375.82 cpu 326.31 slowest 58.9
  v11.2.0    missed 37.31 over 396.95 under 455.02 bill 2618.86 kwh 1450.55 cpu 645.70 slowest 96.7

WORSE THAN v11.2.0 (87b3510e): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->18.32
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->20.49
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->8.26 over 85.62->85.62 under 0.00->0.00 bill 9.74->9.64 kwh 10.44->10.29 cpu 2.21->17.95
  rooms T h15         house 15                                                                 missed 48.73->0.00 over 6.24->7.11 under 0.00->0.00 bill 233.35->226.83 kwh 49.51->49.96 cpu 39.09->13.84
  water T h19         house 19                                                                 missed 0.55->0.91 over 0.59->0.13 under 0.00->0.00 bill 26.24->19.79 kwh 27.37->17.72 cpu 4.77->6.47
  count 5
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (batchD): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.85
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->20.16
  rooms I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->4.51 over 1.90->2.06 under 0.00->0.00 bill 29.94->30.31 kwh 22.64->23.16 cpu 3.00->3.24
  rooms I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->0.03 over 3.30->7.02 under 0.00->0.00 bill 23.64->29.21 kwh 16.68->20.63 cpu 2.49->10.12
  rooms S 837         837 valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_c   missed 187.22->23.53 over 4.81->104.78 under 0.00->0.00 bill 53.20->174.87 kwh 45.99->129.35 cpu 10.59->39.53
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->15.96 over 7.46->139.35 under 0.00->0.00 bill 23.45->143.10 kwh 22.45->98.77 cpu 10.56->83.72
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->2.08 over 13.53->162.51 under 0.00->0.00 bill 18.82->133.29 kwh 17.19->93.08 cpu 5.87->72.51
  water T c11         cell 11                                                                  missed 2.68->4.78 over 1.27->1.38 under 0.00->0.00 bill 25.88->25.60 kwh 25.37->24.85 cpu 2.67->3.63
  water T c3          cell 3                                                                   missed 0.73->1.02 over 0.11->0.16 under 0.00->0.00 bill 31.24->27.67 kwh 28.86->28.02 cpu 4.95->7.58
  rooms T h15         house 15                                                                 missed 48.73->0.14 over 6.24->8.78 under 0.00->0.00 bill 233.35->237.17 kwh 49.51->50.35 cpu 39.09->28.55
  water T h19         house 19                                                                 missed 0.55->1.10 over 0.59->0.59 under 0.00->0.00 bill 26.24->20.69 kwh 27.37->20.99 cpu 4.77->10.73
  water T h23         house 23                                                                 missed 0.55->1.44 over 2.32->2.32 under 0.00->0.00 bill 36.69->25.12 kwh 30.58->20.93 cpu 2.25->3.91
  count 12
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (ca2af75a): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.96
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.47
  water I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->11.08 over 1.90->0.00 under 0.00->0.00 bill 29.94->30.29 kwh 22.64->19.10 cpu 3.00->4.95
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->19.10 over 85.62->82.76 under 0.00->0.00 bill 9.74->9.97 kwh 10.44->8.66 cpu 2.21->2.73
  water I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->9.61 over 3.30->0.95 under 0.00->0.00 bill 23.64->24.20 kwh 16.68->15.00 cpu 2.49->2.62
  water T h11         house 11                                                                 missed 0.72->0.98 over 1.78->1.74 under 0.00->0.00 bill 26.79->21.34 kwh 22.33->17.79 cpu 2.74->1.71
  water T h19         house 19                                                                 missed 0.55->1.61 over 0.59->0.00 under 0.00->0.00 bill 26.24->22.34 kwh 27.37->14.89 cpu 4.77->13.27
  water T h23         house 23                                                                 missed 0.55->0.63 over 2.32->2.32 under 0.00->0.00 bill 36.69->23.28 kwh 30.58->19.40 cpu 2.25->1.58
  water T h27         house 27                                                                 missed 1.29->2.62 over 11.80->11.80 under 0.00->0.00 bill 73.34->61.38 kwh 57.40->43.91 cpu 9.95->28.34
  count 9
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (ca2af75a+repair): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.72
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.85
  water I 133         133 no_valve/zones=False/wood=True/dhw=combi custom/buffer=large/valve   missed 8.43->11.08 over 1.90->0.00 under 0.00->0.00 bill 29.94->30.29 kwh 22.64->19.10 cpu 3.00->5.79
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->19.10 over 85.62->82.76 under 0.00->0.00 bill 9.74->9.97 kwh 10.44->8.66 cpu 2.21->3.06
  water I 693         693 two_tank_4way/zones=True/wood=True/dhw=combi custom/buffer=large/v   missed 4.42->9.61 over 3.30->0.95 under 0.00->0.00 bill 23.64->24.20 kwh 16.68->15.00 cpu 2.49->2.72
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->206.81 over 7.46->8.17 under 0.00->0.00 bill 23.45->23.37 kwh 22.45->22.55 cpu 10.56->8.71
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->199.91 over 13.53->14.35 under 0.00->0.00 bill 18.82->19.13 kwh 17.19->17.40 cpu 5.87->3.39
  water T h11         house 11                                                                 missed 0.72->0.98 over 1.78->1.74 under 0.00->0.00 bill 26.79->21.34 kwh 22.33->17.79 cpu 2.74->1.73
  water T h19         house 19                                                                 missed 0.55->1.61 over 0.59->0.00 under 0.00->0.00 bill 26.24->22.34 kwh 27.37->14.89 cpu 4.77->13.12
  water T h23         house 23                                                                 missed 0.55->0.63 over 2.32->2.32 under 0.00->0.00 bill 36.69->23.28 kwh 30.58->19.40 cpu 2.25->1.75
  water T h27         house 27                                                                 missed 1.29->2.62 over 11.80->11.80 under 0.00->0.00 bill 73.34->61.38 kwh 57.40->43.91 cpu 9.95->35.30
  count 11
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

WORSE THAN v11.2.0 (candidate): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws
  water D two tank + wood coil, learned leaky, pump worsetwo tank + wood coil, learned leaky, pump worse                          missed 0.75->0.85 over 0.00->0.00 under 0.01->0.02 bill 98.01->95.10 kwh 63.75->61.48 cpu 36.45->17.62
  water D two tank + wood coil, own solartwo tank + wood coil, own solar                                          missed 0.15->0.26 over 0.00->0.00 under 0.01->0.02 bill 67.26->64.83 kwh 43.59->41.99 cpu 34.50->19.42
  water I 177         177 no_valve/zones=True/wood=False/dhw=combi external_station/buffer=p   missed 7.03->8.40 over 85.62->85.62 under 0.00->0.00 bill 9.74->9.64 kwh 10.44->10.30 cpu 2.21->17.73
  rooms S 847         847 valve_upper_direct_slab/zones=True/wood=False/dhw=combi external_s   missed 207.47->206.81 over 7.46->8.17 under 0.00->0.00 bill 23.45->23.37 kwh 22.45->22.55 cpu 10.56->8.24
  rooms S 855         855 valve_upper_direct_slab/zones=True/wood=False/dhw=combi custom/buf   missed 201.77->199.91 over 13.53->14.35 under 0.00->0.00 bill 18.82->19.13 kwh 17.19->17.40 cpu 5.87->3.36
  water T h19         house 19                                                                 missed 0.55->2.14 over 0.59->0.08 under 0.00->0.00 bill 26.24->19.38 kwh 27.37->16.76 cpu 4.77->5.50
  count 6
  houses without a combi store whose plan is v11.2.0's to the bit: 23 of 45

NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 45 []

over 30 s: [('87b3510e', 'D minimal + pump outlet 55 C, combi, pins', 54.46), ('87b3510e', 'D minimal + pump outlet 55 C, combi, pins', 56.07), ('87b3510e', 'D two tank + valve smart_write, pins', 30.46), ('87b3510e', 'D two tank + valve smart_write, pins', 34.2), ('87b3510e', 'D two tank + wood coil, pins', 37.86), ('87b3510e', 'D two tank + wood coil, pins', 41.03), ('87b3510e', 'I 231', 44.35), ('87b3510e', 'I 231', 45.24), ('87b3510e', 'X row 20', 59.77), ('87b3510e', 'X row 20', 60.09), ('batchD', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 54.94), ('batchD', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 56.12), ('batchD', 'D minimal + pump outlet 55 C, combi, own solar', 134.96), ('batchD', 'D minimal + pump outlet 55 C, combi, own solar', 146.89), ('batchD', 'D minimal + pump outlet 55 C, combi, pins', 144.5), ('batchD', 'D minimal + pump outlet 55 C, combi, pins', 147.3), ('batchD', 'D two tank + valve smart_write, pins', 31.65), ('batchD', 'D two tank + valve smart_write, pins', 34.91), ('batchD', 'D two tank + wood coil, pins', 39.64), ('batchD', 'D two tank + wood coil, pins', 41.48), ('batchD', 'I 177', 32.04), ('batchD', 'I 231', 82.12), ('batchD', 'I 231', 93.25), ('batchD', 'S 837', 38.37), ('batchD', 'S 837', 40.7), ('batchD', 'S 847', 49.69), ('batchD', 'S 847', 117.74), ('batchD', 'S 855', 56.81), ('batchD', 'S 855', 88.21), ('batchD', 'T h15', 39.49), ('batchD', 'T h3', 31.76), ('batchD', 'T h3', 34.91), ('batchD', 'X row 20', 58.23), ('batchD', 'X row 20', 60.2), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 37.71), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 38.09), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, own solar', 70.76), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, own solar', 73.03), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, pins', 47.99), ('ca2af75a', 'D minimal + pump outlet 55 C, combi, pins', 49.31), ('ca2af75a', 'D two tank + valve smart_write, pins', 31.32), ('ca2af75a', 'D two tank + valve smart_write, pins', 33.52), ('ca2af75a', 'D two tank + wood coil, pins', 36.89), ('ca2af75a', 'D two tank + wood coil, pins', 40.56), ('ca2af75a', 'I 231', 33.14), ('ca2af75a', 'I 231', 70.72), ('ca2af75a', 'X row 20', 59.33), ('ca2af75a', 'X row 20', 59.6), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 32.52), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, learned leaky, pump worse', 34.18), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, own solar', 56.55), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, own solar', 58.7), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, pins', 49.82), ('ca2af75a+repair', 'D minimal + pump outlet 55 C, combi, pins', 56.2), ('ca2af75a+repair', 'D two tank + valve smart_write, pins', 32.45), ('ca2af75a+repair', 'D two tank + valve smart_write, pins', 34.19), ('ca2af75a+repair', 'D two tank + wood coil, pins', 37.74), ('ca2af75a+repair', 'D two tank + wood coil, pins', 40.33), ('ca2af75a+repair', 'I 231', 38.5), ('ca2af75a+repair', 'I 231', 74.88), ('ca2af75a+repair', 'T h27', 31.89), ('ca2af75a+repair', 'T h27', 38.7), ('ca2af75a+repair', 'T h3', 31.97), ('ca2af75a+repair', 'X row 20', 58.95), ('ca2af75a+repair', 'X row 20', 61.14), ('candidate', 'D minimal + pump outlet 55 C, combi, pins', 30.4), ('candidate', 'D two tank + valve smart_write, pins', 31.73), ('candidate', 'D two tank + wood coil, pins', 36.97), ('candidate', 'D two tank + wood coil, pins', 40.49), ('candidate', 'I 231', 45.79), ('candidate', 'I 231', 46.8), ('candidate', 'X row 20', 58.6), ('candidate', 'X row 20', 58.87), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, own solar', 30.95), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, own solar', 34.04), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, pins', 33.2), ('v11.2.0', 'D minimal + pump outlet 55 C, combi, pins', 33.9), ('v11.2.0', 'D two tank + valve smart_write, learned leaky, pump worse', 68.86), ('v11.2.0', 'D two tank + valve smart_write, learned leaky, pump worse', 73.02), ('v11.2.0', 'D two tank + valve smart_write, own solar', 73.85), ('v11.2.0', 'D two tank + valve smart_write, own solar', 81.04), ('v11.2.0', 'D two tank + valve smart_write, pins', 58.25), ('v11.2.0', 'D two tank + valve smart_write, pins', 58.77), ('v11.2.0', 'D two tank + wood coil, learned leaky, pump worse', 33.34), ('v11.2.0', 'D two tank + wood coil, learned leaky, pump worse', 39.55), ('v11.2.0', 'D two tank + wood coil, own solar', 32.28), ('v11.2.0', 'D two tank + wood coil, own solar', 36.72), ('v11.2.0', 'D two tank + wood coil, pins', 55.22), ('v11.2.0', 'D two tank + wood coil, pins', 60.38), ('v11.2.0', 'I 231', 32.81), ('v11.2.0', 'I 231', 36.22), ('v11.2.0', 'T h15', 66.39), ('v11.2.0', 'X row 20', 95.82), ('v11.2.0', 'X row 20', 96.67), ('v11.2.0', 'X row 8', 35.35), ('v11.2.0', 'X row 8', 43.79)]
go.sh 3/4 ends rc 0
```
