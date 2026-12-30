# stress.py scenarios judged against neither main nor 2ac50c3b08 (tree 948da55b12)

Main is dfbf802919 (production code identical to a5b4956115). Seconds are solve CPU seconds of one solve, one thread, Haswell kernel, on a loaded shared 4-core box (load 5-11), so indicative only; evaluations are counts.

Sweep rows (54): 'replanned' means the objective differs from the baseline's by more than 1e-6 relative (tests/stress.py:3294, :512), so the evaluation, simulate and kernel channels, the median CPU channel and, for the 20 family members, the production-call channels skip the scenario against both refs. Each still has a recorded budget, and its CPU enters the whole-sweep sum against GOLDEN_REF (:2145-2195).

| scenario | why unjudged | evaluations | seconds | source | evals main | evals 2ac50c3b08 |
|---|---|---|---|---|---|---|
| winter/1z/space | replanned vs main and 2ac | 60 | 0.08 | local solve | 58 | 58 |
| winter/1z/dhw | replanned vs main and 2ac | 78 | 0.16 | local solve | 78 | 78 |
| winter/2z/space | replanned vs main and 2ac | 1512 | 1.43 | local solve | 1314 | 1326 |
| winter/2z/dhw | replanned vs main and 2ac | 1504 | 1.57 | local solve | 1454 | 1668 |
| winter_extreme/1z/space | replanned vs main and 2ac | 76 | 0.10 | local solve | 76 | 76 |
| winter_extreme/1z/dhw | replanned vs main and 2ac | 80 | 0.19 | local solve | 80 | 80 |
| winter_extreme/2z/space | replanned vs main and 2ac | 1170 | 1.61 | local solve | 1322 | 1760 |
| winter_extreme/2z/dhw | replanned vs main and 2ac | 1754 | 2.10 | local solve | 1722 | 1624 |
| winter_mild/1z/space | replanned vs main and 2ac | 900 | 0.75 | local solve | 858 | 858 |
| winter_mild/1z/dhw | replanned vs main and 2ac | 838 | 0.89 | local solve | 1012 | 1012 |
| winter_mild/2z/space | replanned vs main and 2ac | 1226 | 1.49 | local solve | 1360 | 1430 |
| winter_mild/2z/dhw | replanned vs main and 2ac | 1574 | 1.89 | local solve | 1796 | 1510 |
| shoulder/1z/space | replanned vs main and 2ac | 910 | 0.79 | local solve | 536 | 536 |
| shoulder/1z/dhw | replanned vs main and 2ac | 1102 | 1.06 | local solve | 876 | 876 |
| shoulder/2z/space | replanned vs main and 2ac | 932 | 0.98 | local solve | 1100 | 914 |
| shoulder/2z/dhw | replanned vs main and 2ac | 1366 | 1.33 | local solve | 1156 | 1166 |
| summer/1z/space | replanned vs main and 2ac | 30 | 0.04 | local solve | 34 | 34 |
| summer/1z/dhw | replanned vs main and 2ac | 48 | 0.11 | local solve | 58 | 58 |
| summer/2z/space | replanned vs main and 2ac | 24 | 0.08 | local solve | 24 | 24 |
| summer/2z/dhw | replanned vs main and 2ac | 30 | 0.12 | local solve | 30 | 30 |
| summer_negative/1z/space | replanned vs main and 2ac | 30 | 0.05 | local solve | 34 | 34 |
| summer_negative/1z/dhw | replanned vs main and 2ac | 48 | 0.11 | local solve | 58 | 58 |
| summer_negative/2z/space | replanned vs main and 2ac | 24 | 0.05 | local solve | 24 | 24 |
| summer_negative/2z/dhw | replanned vs main and 2ac | 30 | 0.09 | local solve | 30 | 30 |
| flat/1z/space | replanned vs main and 2ac | 642 | 0.60 | local solve | 700 | 700 |
| flat/1z/dhw | replanned vs main and 2ac | 874 | 0.89 | local solve | 850 | 850 |
| flat/2z/space | replanned vs main and 2ac | 1288 | 1.32 | local solve | 1130 | 1088 |
| flat/2z/dhw | replanned vs main and 2ac | 1528 | 1.62 | local solve | 1602 | 1498 |
| winter/cycle | replanned vs main and 2ac | 1936 | 2.45 | local solve | 2052 | 2120 |
| winter/pv | replanned vs main and 2ac | 1504 | 1.50 | local solve | 1454 | 1668 |
| winter/pv+cycle | replanned vs main and 2ac | 1936 | 2.33 | local solve | 2052 | 2120 |
| winter/tariff | replanned vs main and 2ac | 1784 | 2.13 | local solve | 2302 | 2128 |
| winter/tariff+cycle | replanned vs main and 2ac | 2334 | 2.97 | local solve | 2004 | 2044 |
| winter/tariff+pv | replanned vs main and 2ac | 1784 | 1.84 | local solve | 2302 | 2128 |
| winter/tariff+pv+cycle | replanned vs main and 2ac | 2334 | 2.91 | local solve | 2004 | 2044 |
| shoulder/cycle | replanned vs main and 2ac | 1626 | 1.46 | local solve | 1526 | 1398 |
| shoulder/pv | replanned vs main and 2ac | 2464 | 2.33 | local solve | 2732 | 2632 |
| shoulder/pv+cycle | replanned vs main and 2ac | 2114 | 2.99 | local solve | 3036 | 2814 |
| shoulder/tariff | replanned vs main and 2ac | 1738 | 2.27 | local solve | 1992 | 1990 |
| shoulder/tariff+cycle | replanned vs main and 2ac | 2280 | 2.93 | local solve | 2534 | 2524 |
| shoulder/tariff+pv | replanned vs main and 2ac | 2232 | 2.98 | local solve | 2068 | 2156 |
| shoulder/tariff+pv+cycle | replanned vs main and 2ac | 3450 | 4.73 | local solve | 3436 | 3380 |
| light_new/winter | replanned vs main and 2ac | 1208 | 1.37 | local solve | 1596 | 1596 |
| light_new/shoulder | replanned vs main and 2ac | 26 | 0.07 | local solve | 364 | 364 |
| heavy_old/winter | replanned vs main and 2ac | 978 | 1.15 | local solve | 776 | 776 |
| heavy_old/shoulder | replanned vs main and 2ac | 1122 | 0.85 | local solve | 1162 | 1162 |
| typical_slab/winter | replanned vs main and 2ac | 72 | 0.15 | local solve | 76 | 76 |
| typical_slab/shoulder | replanned vs main and 2ac | 1412 | 1.67 | local solve | 1588 | 1588 |
| summer/1z/dhw/fuse-cap | replanned vs main and 2ac | 48 | 0.17 | local solve | 58 | 58 |
| summer/2z/dhw/pin-off | replanned vs main and 2ac | 30 | 0.15 | local solve | 30 | 30 |
| winter/1z/space/pin-off | replanned vs main and 2ac | 60 | 0.10 | local solve | 58 | 58 |
| summer/1z/space/valve | replanned vs main and 2ac | 30 | 0.19 | local solve | 30 | 30 |
| summer/2z/space/valve-direct-slab | replanned vs main and 2ac | 52 | 0.23 | local solve | 38 | 38 |
| summer/2z/space/wood-two-tank | replanned vs main and 2ac | 22 | 0.24 | local solve | 22 | 22 |
| edge: very cold start | edge section: invariants only, no eval/time baseline or budget | 214 | 0.35 | local solve | - | - |
| edge: overheated start | edge section: invariants only, no eval/time baseline or budget | 36 | 0.10 | local solve | - | - |
| edge: empty tank | edge section: invariants only, no eval/time baseline or budget | 760 | 0.68 | local solve | - | - |
| edge: boiling tank | edge section: invariants only, no eval/time baseline or budget | 70 | 0.10 | local solve | - | - |
| edge: legionella overdue | edge section: invariants only, no eval/time baseline or budget | 84 | 0.12 | local solve | - | - |
| edge: collapsed comfort band | edge section: invariants only, no eval/time baseline or budget | 2384 | 2.08 | local solve | - | - |
| edge: enormous band | edge section: invariants only, no eval/time baseline or budget | 38 | 0.15 | local solve | - | - |
| edge: tiny pump | edge section: invariants only, no eval/time baseline or budget | 62 | 0.14 | local solve | - | - |
| edge: huge pump | edge section: invariants only, no eval/time baseline or budget | 1022 | 0.82 | local solve | - | - |
| edge: tiny tank | edge section: invariants only, no eval/time baseline or budget | 68 | 0.14 | local solve | - | - |
| edge: enormous tank | edge section: invariants only, no eval/time baseline or budget | 996 | 1.00 | local solve | - | - |
| edge: no demand windows | edge section: invariants only, no eval/time baseline or budget | 80 | 0.18 | local solve | - | - |
| edge: all-day window | edge section: invariants only, no eval/time baseline or budget | 86 | 0.21 | local solve | - | - |
| edge: six hour horizon | edge section: invariants only, no eval/time baseline or budget | 72 | 0.05 | local solve | - | - |
| edge: 48 hour horizon | edge section: invariants only, no eval/time baseline or budget | 954 | 1.89 | local solve | - | - |
| edge: negative prices | edge section: invariants only, no eval/time baseline or budget | 48 | 0.08 | local solve | - | - |
| edge: external heat | edge section: invariants only, no eval/time baseline or budget | 70 | 0.09 | local solve | - | - |
| econ: winter 1z space | economics/property case: no eval/time baseline or budget | 60 | 0.05 | local solve | - | - |
| econ: winter_extreme 1z space | economics/property case: no eval/time baseline or budget | 76 | 0.07 | local solve | - | - |
| econ: shoulder 1z space | economics/property case: no eval/time baseline or budget | 910 | 0.63 | local solve | - | - |
| econ: flat 1z space | economics/property case: no eval/time baseline or budget | 642 | 0.57 | local solve | - | - |
| econ: winter cycling 3 | economics/property case: no eval/time baseline or budget | 86 | 0.40 | local solve | - | - |
| econ: shoulder pv | economics/property case: no eval/time baseline or budget | 2072 | 1.98 | local solve | - | - |
| econ: cop 1.4 | economics/property case: no eval/time baseline or budget | 72 | 0.08 | local solve | - | - |
| econ: light_new space | economics/property case: no eval/time baseline or budget | 1036 | 0.93 | local solve | - | - |
| econ: heavy_old space | economics/property case: no eval/time baseline or budget | 864 | 0.78 | local solve | - | - |
| edge2: tiny pump space-only | economics/property case: no eval/time baseline or budget | 20 | 0.04 | local solve | - | - |
| edge2: fire on, tank 52 | economics/property case: no eval/time baseline or budget | 68 | 0.17 | local solve | - | - |
| edge2: fire off, tank 52 | economics/property case: no eval/time baseline or budget | 78 | 0.17 | local solve | - | - |
| econ: comfort weight 5 | economics/property case: no eval/time baseline or budget | 60 | 0.06 | local solve | - | - |
| econ: comfort weight 10 | economics/property case: no eval/time baseline or budget | 258 | 0.24 | local solve | - | - |
| econ: comfort weight 20 | economics/property case: no eval/time baseline or budget | 282 | 0.30 | local solve | - | - |
| econ: comfort weight 40 | economics/property case: no eval/time baseline or budget | 304 | 0.29 | local solve | - | - |
| econ: price wobble 0 | economics/property case: no eval/time baseline or budget | 60 | 0.07 | local solve | - | - |
| econ: price wobble 1 | economics/property case: no eval/time baseline or budget | 62 | 0.07 | local solve | - | - |
