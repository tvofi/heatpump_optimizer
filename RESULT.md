done

# m1-times

Decision: the speed evidence asked for before pull request #5029 merges.

Trees: head 897ad68493c99734f24491af63b52992f74ad281, main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1, before 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205; main2 is a second process on the main tree (null control).
Method: one long-lived process per arm, each importing that tree's tests/stress.py and calling build_case on its own sweep_combinations() entry; one solve at a time, arm order rotated per scenario and repeat; one unrecorded warm-up solve per process. CPU is stress.py solve_cpu_ms. Script: drive.py and worker.py; raw numbers: raw.json.
Reading: null main2/main spans 0.865 to 1.090 per scenario, so ratios within about 14% of 1 are not distinguishable from noise in a single scenario. Evals, steps and objective did not vary between repeats.

python 3.14.7, numpy 2.5.5, scipy 1.18.1, OPENBLAS_CORETYPE=Haswell, one thread, 4 CPUs, 5 repeats

## Ratios of median CPU

| scenario | head/main | head/before | null main2/main |
|---|---|---|---|
| flat/2z/dhw | 0.539 | 1.062 | 1.011 |
| flat/2z/space | 0.468 | 0.921 | 0.992 |
| shoulder/2z/dhw | 0.535 | 1.028 | 0.953 |
| shoulder/2z/space | 0.558 | 1.105 | 1.006 |
| shoulder/pv | 0.479 | 1.060 | 0.865 |
| shoulder/tariff+cycle | 0.600 | 0.994 | 1.076 |
| winter/2z/dhw | 0.524 | 0.842 | 0.991 |
| winter/pv | 0.529 | 0.852 | 0.951 |
| winter/tariff | 0.648 | 1.068 | 0.915 |
| winter/tariff+cycle | 0.507 | 0.938 | 1.039 |
| winter/tariff+pv | 0.686 | 0.895 | 1.005 |
| winter/tariff+pv+cycle | 0.493 | 0.940 | 1.090 |
| winter_extreme/2z/space | 0.427 | 0.687 | 0.985 |
| winter_mild/2z/space | 0.722 | 1.385 | 1.029 |

- head/main: worst 0.722 (winter_mild/2z/space); best 0.427 (winter_extreme/2z/space); geometric mean 0.545
- head/before: worst 1.385 (winter_mild/2z/space); best 0.687 (winter_extreme/2z/space); geometric mean 0.972
- main2/main: worst 1.090 (winter/tariff+pv+cycle); best 0.865 (shoulder/pv); geometric mean 0.992

## Per scenario and tree

| scenario | tree | CPU ms median (min-max) | solver evals | simulate steps | objective |
|---|---|---|---|---|---|
| flat/2z/dhw | head | 2957.0 (2930.4-3323.8) | 1602 | 7159996 | 108.30467053236706 |
| flat/2z/dhw | main | 5485.3 (5341.6-5885.6) | 2742 | 12450460 | 108.4312656746223 |
| flat/2z/dhw | before | 2783.8 (2616.3-3447.3) | 1498 | 6694204 | 108.47009361693398 |
| flat/2z/dhw | main2 | 5543.8 (5216.4-5714.3) | 2742 | 12450460 | 108.4312656746223 |
| flat/2z/space | head | 2054.1 (1988.9-3095.9) | 1130 | 5225856 | 99.60062521605606 |
| flat/2z/space | main | 4385.5 (4337.8-6153.0) | 2338 | 10620288 | 100.08220726514732 |
| flat/2z/space | before | 2230.2 (1933.6-2663.3) | 1088 | 4984032 | 100.08220726514732 |
| flat/2z/space | main2 | 4351.0 (4074.0-6257.0) | 2338 | 10620288 | 100.08220726514732 |
| shoulder/2z/dhw | head | 2142.1 (2109.3-2596.4) | 1156 | 5175553 | 10.699019813745632 |
| shoulder/2z/dhw | main | 4003.4 (3677.2-4778.6) | 1986 | 9004225 | 10.691134562945066 |
| shoulder/2z/dhw | before | 2084.5 (2056.8-2679.9) | 1166 | 5212897 | 10.691134667889454 |
| shoulder/2z/dhw | main2 | 3814.7 (3635.0-4087.9) | 1986 | 9004225 | 10.691134562945066 |
| shoulder/2z/space | head | 2103.3 (2007.9-2282.7) | 1100 | 5104896 | 6.876845366170997 |
| shoulder/2z/space | main | 3770.8 (3645.9-4318.9) | 1910 | 8710848 | 6.879006416943475 |
| shoulder/2z/space | before | 1903.3 (1725.1-2542.3) | 914 | 4238880 | 6.879006416943475 |
| shoulder/2z/space | main2 | 3794.4 (3597.8-4428.9) | 1910 | 8710848 | 6.879006416943475 |
| shoulder/pv | head | 5686.2 (5219.3-7520.4) | 2732 | 12616658 | 8.151848967848721 |
| shoulder/pv | main | 11880.5 (9718.1-12357.8) | 5042 | 23354834 | 8.16611877391201 |
| shoulder/pv | before | 5363.2 (5062.2-6334.5) | 2632 | 12150962 | 8.166175064117976 |
| shoulder/pv | main2 | 10277.8 (9744.2-12075.2) | 5042 | 23354834 | 8.16611877391201 |
| shoulder/tariff+cycle | head | 5571.1 (5181.7-6429.2) | 2534 | 10882849 | 18.83981290628348 |
| shoulder/tariff+cycle | main | 9292.7 (9197.0-12440.7) | 4510 | 19868257 | 18.80128374695868 |
| shoulder/tariff+cycle | before | 5602.5 (4956.0-6580.8) | 2524 | 10657345 | 18.80128374695868 |
| shoulder/tariff+cycle | main2 | 10001.8 (9152.3-11181.6) | 4510 | 19868257 | 18.80128374695868 |
| winter/2z/dhw | head | 2794.9 (2604.8-3287.3) | 1454 | 6539144 | 87.79165425820683 |
| winter/2z/dhw | main | 5329.8 (4974.5-5963.4) | 2710 | 12332936 | 87.523181832606 |
| winter/2z/dhw | before | 3319.2 (2922.5-3560.2) | 1668 | 7507976 | 87.77947308458239 |
| winter/2z/dhw | main2 | 5280.6 (4825.2-6168.8) | 2710 | 12332936 | 87.523181832606 |
| winter/pv | head | 3018.5 (2566.9-4064.7) | 1454 | 6539144 | 87.79165425820683 |
| winter/pv | main | 5709.5 (4875.1-6938.4) | 2710 | 12332936 | 87.523181832606 |
| winter/pv | before | 3542.2 (2950.5-4694.0) | 1668 | 7507976 | 87.77947308458239 |
| winter/pv | main2 | 5427.2 (5317.0-6400.9) | 2710 | 12332936 | 87.523181832606 |
| winter/tariff | head | 5232.6 (4396.7-7124.2) | 2302 | 10251412 | 153.23776220795307 |
| winter/tariff | main | 8079.8 (7164.3-10572.3) | 3352 | 15104692 | 154.34796464049893 |
| winter/tariff | before | 4899.9 (4319.0-6664.0) | 2128 | 9497236 | 154.34796464049893 |
| winter/tariff | main2 | 7389.1 (6656.1-10860.4) | 3352 | 15104692 | 154.34796464049893 |
| winter/tariff+cycle | head | 4667.4 (4261.6-5920.7) | 2004 | 9193544 | 152.9213957888599 |
| winter/tariff+cycle | main | 9204.0 (8533.2-12375.3) | 4092 | 18874376 | 152.71653877328518 |
| winter/tariff+cycle | before | 4975.8 (4376.1-5500.6) | 2044 | 9370184 | 153.06817268045535 |
| winter/tariff+cycle | main2 | 9565.4 (8661.0-12189.7) | 4092 | 18874376 | 152.71653877328518 |
| winter/tariff+pv | head | 4788.8 (4473.8-6864.9) | 2302 | 10251412 | 153.23776220795307 |
| winter/tariff+pv | main | 6976.3 (6525.8-9097.5) | 3352 | 15104692 | 154.34796464049893 |
| winter/tariff+pv | before | 5352.8 (4202.5-6030.9) | 2128 | 9497236 | 154.34796464049893 |
| winter/tariff+pv | main2 | 7010.7 (6547.7-8955.5) | 3352 | 15104692 | 154.34796464049893 |
| winter/tariff+pv+cycle | head | 4506.4 (4270.3-5715.0) | 2004 | 9193544 | 152.9213957888599 |
| winter/tariff+pv+cycle | main | 9138.9 (8554.1-14176.5) | 4092 | 18874376 | 152.71653877328518 |
| winter/tariff+pv+cycle | before | 4794.3 (4430.6-5746.9) | 2044 | 9370184 | 153.06817268045535 |
| winter/tariff+pv+cycle | main2 | 9964.8 (8549.8-11796.9) | 4092 | 18874376 | 152.71653877328518 |
| winter_extreme/2z/space | head | 2922.0 (2490.1-3544.6) | 1322 | 6129024 | 111.49289260621678 |
| winter_extreme/2z/space | main | 6848.1 (6267.2-7878.5) | 3226 | 14820096 | 111.47236749222841 |
| winter_extreme/2z/space | before | 4255.2 (3777.4-4715.1) | 1760 | 8177856 | 111.47236749222841 |
| winter_extreme/2z/space | main2 | 6745.1 (6122.8-8733.4) | 3226 | 14820096 | 111.47236749222841 |
| winter_mild/2z/space | head | 3599.7 (2544.3-4037.2) | 1360 | 6296640 | 29.61090111567586 |
| winter_mild/2z/space | main | 4983.9 (4878.7-6066.6) | 2584 | 11783904 | 29.607156861434234 |
| winter_mild/2z/space | before | 2598.2 (2519.3-4157.5) | 1430 | 6613440 | 29.607156861434234 |
| winter_mild/2z/space | main2 | 5126.1 (4867.7-5755.6) | 2584 | 11783904 | 29.607156861434234 |
