# ciproxy-d2-due-0: result

Decision: whether a due disinfection cycle is met no worse on D2's candidate.

head=270a5ff064f180664d48b41365ca7895a426ceb7
target=270a5ff064f180664d48b41365ca7895a426ceb7
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581
prior=24cfe160e6850aa6213e76ff8e1c03743f873e92
job=ff92d0e02bee5a6bb658973e84bc940893be7308
tree=a165b7e8c617bbf6439746e1c277f6a579dc7fb0

Planned commands, each with its rc:
1. `setup_box (fetch refs, verify job-d2-due SHA, Python 3.14 + pinned requirements-ci.txt)` -- rc=0
2. `checkout_worktree (detached worktree at probe/d2-form5 + d2_late overlay)` -- rc=0
3. `bash d2_late/form.sh due-0` -- rc=1

## Environment
- Command: `bash d2_late/form.sh due-0`
- Exit status (`rc.txt`): 1
- Processor model: Intel(R) Xeon(R) CPU @ 2.00GHz
- Python version: Python 3.14.7
- NumPy version: 2.5.5

## d2_late/out/due-0.txt
```
   T c0 30.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 34.69 -> 30.757, missed 11.226 -> 17.109
   T c0 40.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 34.915 -> 29.449, missed 6.454 -> 12.858
   T c0 45.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 34.547 -> 29.605, missed 5.177 -> 10.033
   T c0 50.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 34.508 -> 29.323, missed 4.321 -> 7.359
   T c16 45.0 0 gained cycle None -> 10, peak 61.7 -> 60.0, bill 75.656 -> 78.119, missed 0.284 -> 0.08
   T c18 45.0 0 gained cycle None -> 9, peak 61.82 -> 60.0, bill 75.656 -> 78.343, missed 0.316 -> 0.069
   T c2 30.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 35.657 -> 28.265, missed 8.93 -> 17.101
   T c2 40.0 0 neither cycle None -> None, peak 55.0 -> 54.41, bill 35.346 -> 28.36, missed 7.253 -> 12.871
   T c2 45.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 34.251 -> 27.998, missed 6.045 -> 10.03
   T c2 50.0 0 neither cycle None -> None, peak 55.0 -> 54.65, bill 33.55 -> 27.491, missed 4.684 -> 7.494
   T c4 30.0 0 neither cycle None -> None, peak 55.0 -> 54.2, bill 36.029 -> 26.926, missed 8.914 -> 17.124
   T c4 40.0 0 neither cycle None -> None, peak 55.0 -> 54.09, bill 34.97 -> 26.445, missed 7.214 -> 12.902
   T c4 45.0 0 neither cycle None -> None, peak 55.0 -> 54.04, bill 34.046 -> 25.914, missed 5.951 -> 10.214
   T c4 50.0 0 neither cycle None -> None, peak 55.0 -> 54.38, bill 33.517 -> 25.595, missed 4.876 -> 7.404
   T c6 30.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 109.3 -> 80.247, missed 8.801 -> 17.101
   T c6 40.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 107.922 -> 81.102, missed 6.864 -> 12.849
   T c6 45.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 101.93 -> 83.165, missed 5.71 -> 10.014
   T c6 50.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 101.883 -> 82.804, missed 4.58 -> 7.329
   T c8 30.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 109.3 -> 77.107, missed 8.801 -> 17.101
   T c8 40.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 107.929 -> 77.653, missed 6.865 -> 12.849
   T c8 45.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 101.941 -> 78.962, missed 5.711 -> 9.981
   T c8 50.0 0 neither cycle None -> None, peak 55.0 -> 54.55, bill 103.253 -> 79.302, missed 4.556 -> 7.496
   T h0 30.0 0 gained cycle None -> 32, peak 58.71 -> 60.0, bill 61.111 -> 67.408, missed 2.437 -> 0.199
   T h0 40.0 0 gained cycle None -> 14, peak 62.37 -> 60.0, bill 63.295 -> 60.253, missed 1.128 -> 1.39
   T h0 50.0 0 gained cycle None -> 10, peak 61.78 -> 60.0, bill 60.705 -> 52.512, missed 0.957 -> 0.017
   T h10 30.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 42.153 -> 34.663, missed 6.935 -> 18.187
   T h10 40.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 42.78 -> 30.359, missed 4.906 -> 12.93
   T h10 45.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 41.3 -> 30.19, missed 3.831 -> 9.825
   T h10 50.0 0 neither cycle None -> None, peak 52.32 -> 55.0, bill 32.931 -> 30.26, missed 3.248 -> 7.215
   T h12 30.0 0 gained cycle None -> 12, peak 58.89 -> 60.0, bill 39.931 -> 44.939, missed 2.019 -> 0.06
   T h12 40.0 0 gained cycle None -> 9, peak 58.84 -> 60.0, bill 40.191 -> 42.498, missed 3.337 -> 0.276
   T h12 45.0 0 gained cycle None -> 9, peak 58.8 -> 60.0, bill 39.579 -> 50.135, missed 2.614 -> 0.0
   T h12 50.0 0 gained cycle None -> 9, peak 58.76 -> 60.0, bill 38.584 -> 39.52, missed 1.984 -> 0.0
   T h14 30.0 0 neither cycle None -> None, peak 52.26 -> 55.0, bill 29.879 -> 20.113, missed 6.319 -> 10.376
   T h14 40.0 0 neither cycle None -> None, peak 52.26 -> 55.0, bill 29.683 -> 19.209, missed 4.501 -> 7.526
   T h14 45.0 0 neither cycle None -> None, peak 52.26 -> 55.0, bill 29.617 -> 19.277, missed 3.473 -> 6.319
   T h14 50.0 0 neither cycle None -> None, peak 52.26 -> 55.0, bill 29.586 -> 17.896, missed 2.907 -> 5.764
   T h16 30.0 0 gained cycle None -> 5, peak 56.28 -> 60.0, bill 17.806 -> 19.152, missed 5.506 -> 0.218
   T h16 40.0 0 gained cycle None -> 4, peak 56.11 -> 60.0, bill 17.524 -> 18.924, missed 6.469 -> 0.388
   T h16 45.0 0 neither cycle None -> None, peak 56.01 -> 60.0, bill 17.536 -> 18.416, missed 5.7 -> 2.931
   T h16 50.0 0 gained cycle None -> 2, peak 55.9 -> 60.0, bill 17.334 -> 19.469, missed 5.905 -> 0.071
   T h18 30.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 55.285 -> 51.55, missed 40.543 -> 17.17
   T h18 40.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 66.064 -> 49.457, missed 25.288 -> 11.694
   T h18 45.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 54.855 -> 49.172, missed 42.19 -> 8.749
   T h18 50.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 45.103 -> 47.851, missed 49.887 -> 6.98
   T h2 30.0 0 neither cycle None -> None, peak 55.0 -> 54.39, bill 36.877 -> 29.626, missed 8.789 -> 18.219
   T h2 40.0 0 neither cycle None -> None, peak 55.0 -> 54.18, bill 36.273 -> 28.983, missed 7.214 -> 13.807
   T h2 45.0 0 neither cycle None -> None, peak 55.0 -> 54.58, bill 35.604 -> 28.7, missed 5.923 -> 10.873
   T h2 50.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 34.858 -> 29.0, missed 5.093 -> 7.774
   T h20 30.0 0 gained cycle None -> 5, peak 56.95 -> 60.0, bill 16.689 -> 18.033, missed 4.359 -> 0.062
   T h20 40.0 0 gained cycle None -> 3, peak 56.83 -> 60.0, bill 16.332 -> 17.117, missed 3.097 -> 0.948
   T h20 45.0 0 gained cycle None -> 3, peak 56.81 -> 60.0, bill 16.07 -> 16.816, missed 3.144 -> 0.07
   T h20 50.0 0 gained cycle None -> 2, peak 57.6 -> 60.0, bill 15.758 -> 15.961, missed 1.852 -> 0.44
   T h22 30.0 0 neither cycle None -> None, peak 52.01 -> 54.98, bill 31.816 -> 18.546, missed 6.667 -> 10.849
   T h22 40.0 0 neither cycle None -> None, peak 52.01 -> 54.98, bill 31.817 -> 18.306, missed 4.849 -> 7.813
   T h22 45.0 0 neither cycle None -> None, peak 52.01 -> 55.0, bill 31.817 -> 19.851, missed 3.822 -> 6.491
   T h22 50.0 0 neither cycle None -> None, peak 52.01 -> 55.0, bill 31.817 -> 17.312, missed 3.256 -> 5.931
   T h26 30.0 0 neither cycle None -> None, peak 55.0 -> 54.88, bill 28.741 -> 26.248, missed 7.154 -> 17.234
   T h26 40.0 0 neither cycle None -> None, peak 55.0 -> 54.45, bill 28.135 -> 24.236, missed 5.205 -> 11.585
   T h26 45.0 0 neither cycle None -> None, peak 55.0 -> 54.57, bill 27.468 -> 23.583, missed 4.059 -> 8.585
   T h26 50.0 0 neither cycle None -> None, peak 52.85 -> 52.83, bill 23.153 -> 23.174, missed 2.892 -> 7.15
   T h28 30.0 0 gained cycle None -> 4, peak 57.21 -> 60.0, bill 42.598 -> 40.866, missed 4.936 -> 0.629
   T h28 40.0 0 gained cycle None -> 3, peak 57.15 -> 60.0, bill 42.697 -> 41.584, missed 2.806 -> 0.141
   T h28 45.0 0 gained cycle None -> 3, peak 57.09 -> 60.0, bill 42.653 -> 42.337, missed 2.678 -> 0.11
   T h28 50.0 0 gained cycle None -> 2, peak 57.02 -> 60.0, bill 42.585 -> 42.212, missed 2.581 -> 0.094
   T h30 30.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 285.415 -> 255.435, missed 87.425 -> 17.101
   T h30 40.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 276.952 -> 247.872, missed 95.567 -> 12.849
   T h30 45.0 0 neither cycle None -> None, peak 55.0 -> 55.0, bill 291.732 -> 251.375, missed 70.698 -> 9.981
   T h30 50.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 289.643 -> 249.714, missed 92.287 -> 7.317
   T h4 30.0 0 gained cycle None -> 3, peak 56.65 -> 60.0, bill 16.753 -> 19.502, missed 5.061 -> 1.212
   T h4 40.0 0 neither cycle None -> None, peak 56.57 -> 60.0, bill 16.485 -> 16.517, missed 3.515 -> 0.726
   T h4 45.0 0 gained cycle None -> 2, peak 56.48 -> 60.0, bill 16.335 -> 18.73, missed 3.649 -> 0.0
   T h4 50.0 0 gained cycle None -> 1, peak 56.39 -> 60.0, bill 16.151 -> 18.884, missed 3.413 -> 0.0
   T h6 30.0 0 neither cycle None -> None, peak 55.0 -> 54.99, bill 51.277 -> 42.537, missed 87.104 -> 11.175
   T h6 40.0 0 neither cycle None -> None, peak 54.13 -> 54.99, bill 44.018 -> 40.424, missed 73.886 -> 8.272
   T h6 45.0 0 neither cycle None -> None, peak 54.3 -> 55.0, bill 43.024 -> 45.778, missed 89.712 -> 6.318
   T h6 50.0 0 neither cycle None -> None, peak 55.0 -> 54.98, bill 48.556 -> 41.253, missed 52.344 -> 5.648
   T h8 30.0 0 gained cycle None -> 37, peak 58.42 -> 60.0, bill 193.818 -> 174.789, missed 0.531 -> 0.474
   T h8 40.0 0 gained cycle None -> 32, peak 60.0 -> 60.0, bill 79.671 -> 149.783, missed 0.0 -> 1.084
   T h8 45.0 0 gained cycle None -> 28, peak 60.2 -> 60.0, bill 77.817 -> 127.046, missed 0.146 -> 1.292
### cycles held: due-0-main 24 of 104, due-0-head 50 of 104; lost 0, gained 26, later but in time 11, past the deadline 0; in time 49
```

## Console output
```
=== STEP 1: setup_box ===
Collecting aiohappyeyeballs==2.7.1 (from -r <box>/requirements-ci.txt (line 28))
  Using cached aiohappyeyeballs-2.7.1-py3-none-any.whl (15 kB)
Collecting aiohttp==3.14.5 (from -r <box>/requirements-ci.txt (line 31))
  Using cached aiohttp-3.14.5-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl (1.9 MB)
Collecting aiosignal==1.4.0 (from -r <box>/requirements-ci.txt (line 193))
  Using cached aiosignal-1.4.0-py3-none-any.whl (7.5 kB)
Collecting attrs==26.1.0 (from -r <box>/requirements-ci.txt (line 196))
  Using cached attrs-26.1.0-py3-none-any.whl (67 kB)
Collecting frozenlist==1.8.0 (from -r <box>/requirements-ci.txt (line 199))
  Using cached frozenlist-1.8.0-cp314-cp314-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl (231 kB)
Collecting idna==3.22 (from -r <box>/requirements-ci.txt (line 330))
  Using cached idna-3.22-py3-none-any.whl (70 kB)
Collecting multidict==7.3.0 (from -r <box>/requirements-ci.txt (line 333))
  Using cached multidict-7.3.0-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl (533 kB)
Collecting numpy==2.5.5 (from -r <box>/requirements-ci.txt (line 485))
  Using cached numpy-2.5.5-cp314-cp314-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl (15.7 MB)
Collecting propcache==0.5.4 (from -r <box>/requirements-ci.txt (line 552))
  Using cached propcache-0.5.4-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl (232 kB)
Collecting pyyaml==6.0.5 (from -r <box>/requirements-ci.txt (line 691))
  Using cached pyyaml-6.0.5-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl (820 kB)
Collecting scipy==1.18.1 (from -r <box>/requirements-ci.txt (line 767))
  Using cached scipy-1.18.1-cp314-cp314-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl (35.3 MB)
Collecting threadpoolctl==3.8.0 (from -r <box>/requirements-ci.txt (line 829))
  Using cached threadpoolctl-3.8.0-py3-none-any.whl (32 kB)
Collecting voluptuous==0.16.0 (from -r <box>/requirements-ci.txt (line 832))
  Using cached voluptuous-0.16.0-py3-none-any.whl (31 kB)
Collecting yarl==1.25.1 (from -r <box>/requirements-ci.txt (line 835))
  Using cached yarl-1.25.1-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl (117 kB)
Installing collected packages: voluptuous, threadpoolctl, pyyaml, propcache, numpy, multidict, idna, frozenlist, attrs, aiohappyeyeballs, yarl, scipy, aiosignal, aiohttp

Successfully installed aiohappyeyeballs-2.7.1 aiohttp-3.14.5 aiosignal-1.4.0 attrs-26.1.0 frozenlist-1.8.0 idna-3.22 multidict-7.3.0 numpy-2.5.5 propcache-0.5.4 pyyaml-6.0.5 scipy-1.18.1 threadpoolctl-3.8.0 voluptuous-0.16.0 yarl-1.25.1

[notice] A new release of pip is available: 26.2.1 -> 26.3.1
[notice] To update, run: <box>/bin/python3.14 -m pip install --upgrade pip
Using Python 3.14.7, numpy 2.5.5
=== STEP 2: checkout_worktree ===
Preparing worktree (detached HEAD 270a5ff064)
Updating files:  10% (2350/23349)
Updating files:  11% (2569/23349)
Updating files:  12% (2802/23349)
Updating files:  12% (2911/23349)
Updating files:  13% (3036/23349)
Updating files:  14% (3269/23349)
Updating files:  15% (3503/23349)
Updating files:  16% (3736/23349)
Updating files:  17% (3970/23349)
Updating files:  17% (4003/23349)
Updating files:  18% (4203/23349)
Updating files:  19% (4437/23349)
Updating files:  20% (4670/23349)
Updating files:  21% (4904/23349)
Updating files:  22% (5137/23349)
Updating files:  23% (5371/23349)
Updating files:  24% (5604/23349)
Updating files:  25% (5838/23349)
Updating files:  25% (6047/23349)
Updating files:  26% (6071/23349)
Updating files:  27% (6305/23349)
Updating files:  28% (6538/23349)
Updating files:  29% (6772/23349)
Updating files:  30% (7005/23349)
Updating files:  30% (7043/23349)
Updating files:  31% (7239/23349)
Updating files:  32% (7472/23349)
Updating files:  32% (7539/23349)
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
Updating files:  42% (9811/23349)
Updating files:  43% (10041/23349)
Updating files:  44% (10274/23349)
Updating files:  45% (10508/23349)
Updating files:  46% (10741/23349)
Updating files:  47% (10975/23349)
Updating files:  48% (11208/23349)
Updating files:  49% (11442/23349)
Updating files:  50% (11675/23349)
Updating files:  50% (11716/23349)
Updating files:  51% (11908/23349)
Updating files:  52% (12142/23349)
Updating files:  53% (12375/23349)
Updating files:  54% (12609/23349)
Updating files:  55% (12842/23349)
Updating files:  56% (13076/23349)
Updating files:  56% (13146/23349)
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
Updating files:  77% (18075/23349)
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
Updating files:  99% (23162/23349)
Updating files: 100% (23349/23349)
Updating files: 100% (23349/23349), done.
HEAD is now at 270a5ff A combi store's charge is limited where the step ends, not where it starts
=== STEP 3: bash d2_late/form.sh due-0 ===
```

### Failed command: `bash d2_late/form.sh due-0 (rc=1)`

FAIL lines (+3 context lines):
    | (no FAIL line in output)

Last 40 lines:
    | Updating files:  66% (15411/23349)
    | Updating files:  67% (15644/23349)
    | Updating files:  68% (15878/23349)
    | Updating files:  69% (16111/23349)
    | Updating files:  70% (16345/23349)
    | Updating files:  71% (16578/23349)
    | Updating files:  72% (16812/23349)
    | Updating files:  73% (17045/23349)
    | Updating files:  74% (17279/23349)
    | Updating files:  75% (17512/23349)
    | Updating files:  76% (17746/23349)
    | Updating files:  77% (17979/23349)
    | Updating files:  77% (18075/23349)
    | Updating files:  78% (18213/23349)
    | Updating files:  79% (18446/23349)
    | Updating files:  80% (18680/23349)
    | Updating files:  81% (18913/23349)
    | Updating files:  82% (19147/23349)
    | Updating files:  83% (19380/23349)
    | Updating files:  84% (19614/23349)
    | Updating files:  85% (19847/23349)
    | Updating files:  86% (20081/23349)
    | Updating files:  87% (20314/23349)
    | Updating files:  88% (20548/23349)
    | Updating files:  89% (20781/23349)
    | Updating files:  90% (21015/23349)
    | Updating files:  91% (21248/23349)
    | Updating files:  92% (21482/23349)
    | Updating files:  93% (21715/23349)
    | Updating files:  94% (21949/23349)
    | Updating files:  95% (22182/23349)
    | Updating files:  96% (22416/23349)
    | Updating files:  97% (22649/23349)
    | Updating files:  98% (22883/23349)
    | Updating files:  99% (23116/23349)
    | Updating files:  99% (23162/23349)
    | Updating files: 100% (23349/23349)
    | Updating files: 100% (23349/23349), done.
    | HEAD is now at 270a5ff A combi store's charge is limited where the step ends, not where it starts
    | === STEP 3: bash d2_late/form.sh due-0 ===

reason: form.sh due-0 ended without printing end rc line
VERDICT: FAIL
