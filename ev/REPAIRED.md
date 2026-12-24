The solver repair in batch B against main 4230235afbe0edc4e69dd97d00a50e8d09b10683 and against batch B before it, 34c7dc7bb5f9291bd224e744c585fd4763686c79.
Machine: Apple silicon, macOS; solver figures differ between machines. Counts only. The cells are Table A's of ANSWER.md.
Measured on 87e5981ccfacf78481793bb6dc1516b0290ea432, the repair's first form. The form that is in batch B, 8c52bad3eb04c243874f45825c0fbb2d6983294a (head
c40a9ce5799baf6e26dbd117a20d75baee85b29c), was measured on 10 cells: every step of both plans, the price, the evaluations and the starts are the same, bit for bit:
base room20.5 tank47 winter cycle2 nocycle nocycle-thr2.5 winter-nocycle clamp clamp-nocycle 
"new" is the repaired solver. Prices in kr with the start cost; "@main" uses main's peak sum, "@B" batch B's.

cell               main@main   new@main     diff    main@B     new@B      diff   new-B@B   evals main->B->new
price0.9             18.8331    17.7604   -1.0727    18.8331    17.7606   -1.0725   -0.0100   2078->1828->1774
price1.1             20.9764    19.8571   -1.1193    21.0210    19.8576   -1.1634   -1.1274   2358->2050->1732
peak15               19.0557    18.0143   -1.0415    19.0896    18.0143   -1.0754   -1.0080   2330->2062->1588
peak25               20.8323    19.6047   -1.2275    20.8323    19.6051   -1.2272   -1.2272   2584->2334->1892
thr2.5               30.0053    29.7429   -0.2623    30.0053    29.7430   -0.2623   -0.1868   2242->1910->1142
thr3.5               14.7597    14.6964   -0.0633    14.7597    14.6964   -0.0633   -0.0564   2540->2116->2484
tank47               19.7827    17.9718   -1.8109    19.7948    17.9721   -1.8228   -1.7615   2122->2456->2426
tank53               19.4590    18.4719   -0.9871    19.4708    18.4722   -0.9986   -1.0041   2302->1870->1804
nocycle              15.4882    15.4006   -0.0877    15.5500    15.4006   -0.1494   +0.0000   1598->1670->1670
nocycle-price0.9     14.5205    14.3002   -0.2203    14.5776    14.3004   -0.2772   +0.0000   1690->1622->1622
nocycle-price1.1     16.4147    16.3049   -0.1098    16.4384    16.3051   -0.1334   +0.0000   1790->1808->1808
nocycle-peak15       14.2943    14.2061   -0.0881    14.3016    14.2063   -0.0953   +0.0000   1796->2070->2070
nocycle-peak25       16.5841    16.3834   -0.2008    16.6404    16.3834   -0.2570   +0.0000   1714->1706->1706
nocycle-thr2.5       25.3615    25.3412   -0.0202    25.5503    25.3412   -0.2091   +0.0000   1700->1370->1370
nocycle-tank47       15.5822    15.4931   -0.0890    15.6046    15.4932   -0.1113   +0.0000   1970->1540->1540
winter              156.4275   154.1722   -2.2553   157.5468   154.1722   -3.3745   -2.0103   1828->2046->2318
winter-nocycle      154.5997   154.4425   -0.1572   154.9231   154.4426   -0.4804   +0.0000   2026->2336->2336
cycle0.5             16.8468    16.7843   -0.0625    16.8649    16.7843   -0.0807   -0.5413   2430->2238->2042
cycle2               22.8468    22.7724   -0.0743    22.8649    22.7726   -0.0923   -0.2326   2496->2102->1994
base                 18.8468    18.7843   -0.0625    18.8649    18.7843   -0.0807   -1.0413   2430->2134->2042
room20.5             19.0589    19.0070   -0.0520    19.1013    19.0072   -0.0941   -1.1250   1918->1814->2380
room21.5             18.6647    18.6740   +0.0094    18.6832    18.6740   -0.0091   -0.0300   2126->1744->1662
all, new against main, at main's price: cells 22, lower 21, higher 1, equal 0, mean -0.5025, worst +0.0094, best -2.2553
all, new against main, at B's price: cells 22, lower 22, higher 0, equal 0, mean -0.5968, worst -0.0091, best -3.3745
all, new against batch B, at B's price: cells 22, lower 14, higher 0, equal 8, mean -0.5164, worst +0.0000, best -2.0103
all, evaluations main 46068, B 42826, new 41402: -10.1 % on main, -3.3 % on B; worst cell on main (26.80525164113785, 'winter')
with cycling cost, new against main, at main's price: cells 14, lower 13, higher 1, equal 0, mean -0.7201, worst +0.0094, best -2.2553
with cycling cost, new against main, at B's price: cells 14, lower 14, higher 0, equal 0, mean -0.8155, worst -0.0091, best -3.3745
with cycling cost, new against batch B, at B's price: cells 14, lower 14, higher 0, equal 0, mean -0.8116, worst -0.0100, best -2.0103
with cycling cost, evaluations main 31784, B 28704, new 27280: -14.2 % on main, -5.0 % on B; worst cell on main (26.80525164113785, 'winter')
without, new against main, at main's price: cells 8, lower 8, higher 0, equal 0, mean -0.1216, worst -0.0202, best -0.2203
without, new against main, at B's price: cells 8, lower 8, higher 0, equal 0, mean -0.2141, worst -0.0953, best -0.4804
without, new against batch B, at B's price: cells 8, lower 0, higher 0, equal 8, mean +0.0000, worst +0.0000, best +0.0000
without, evaluations main 14284, B 14122, new 14122: -1.1 % on main, +0.0 % on B; worst cell on main (15.30108588351431, 'winter-nocycle')

Without a cycling cost all 8 cells give batch B's plan price and evaluations unchanged: the smooth peak sum is used only in a descent that leaves a start cost out.
An install that cannot duty-cycle prices a start even with no cycling cost set, so the repair reaches it. Three such cells, price of the plan each code ships, at B's peak sum:
  shoulder, cycling cost 1   main 19.9250 (its own sum), B 19.9250, new 18.7421; evaluations 2350 -> 2110 -> 2128
  shoulder, no cycling cost  main 15.9358 (its own sum), B 13.9076, new 14.1099; evaluations 1776 -> 2404 -> 2656
  winter, no cycling cost    main 154.4271 (its own sum), B 155.1277, new 152.7921; evaluations 2224 -> 1950 -> 2038
Rows priced in batches for the descents and the candidates together: base 91569 -> 87436, winter 95352 -> 109217. The larger candidate batch is a small part of it.
