# Measurements of the second round

Run from the root of a tree, `PYTHONPATH=tests/hastub:tests`. Base: `origin/main` at `4989674191`. First figure alone: the first round's prototype. New: `prototype.patch`.

## Solved and replayed

Solved and replayed for one day, -16 to -8 C, coldest room (`spike/lifts.py size`):

| house | today: kWh, promised | new: kWh, promised | new plan if the nameplate is true | if the first figure is true |
|---|---|---|---|---|
| floor, 3 kW, 0.20 | 52.0, 16.61 | 52.0, 16.61 | 16.61 | 16.68 |
| floor, 3 kW, 0.25 | 72.0, 15.76 | 72.0, 15.76 | 15.76 | 16.04 |
| floor, 5 kW, 0.30 | 108.8, 16.39 | 108.8, 16.39 | 16.39 | 16.58 |
| floor, 5 kW, 0.15 | 30.0, 17.07 | 30.0, 17.03 | 17.07 | 17.03 |
| radiators, 3 kW, 0.15 | 32.0, 16.50 | 40.7, 16.59 | 17.70 | 16.59 |
| radiators, 5 kW, 0.25 | 80.5, 16.99 | 91.0, 16.57 | 18.64 | 16.57 |


## Design day

| built for | weather | believes 36 K: kWh, cost, promised, real room | knows its own day |
|---|---|---|---|
| 26 K (-5 C) | -11 to -3 | 27.4, 17.8, 16.80, **16.60** | 29.5, 19.1, 16.79 |
| 51 K (-30 C) | -20 to -12 | 67.1, 60.6, 16.59, **17.08** | 60.2, 52.9, 16.50 |
| 51 K (-30 C) | -30 to -22 | 117.5, 173.2, 15.72, **16.22** | the same plan: the pump runs at its limit |


## Learned loss

| loss learned | belief | kWh, cost, promised | real room if the radiators fit the configured loss | if they fit the true loss |
|---|---|---|---|---|
| 1.5 | configured (new) | 93.3, 117.1, 16.62 | 16.62 | 17.70 |
| 1.5 | learned | 81.1, 85.3, 16.67 | **15.72** | 16.67 |
| 0.6 | configured (new) | 30.0, 19.4, 16.56 | 16.56 | 16.28 |
| 0.6 | learned | 34.0, 23.2, 16.56 | 16.86 | 16.56 |


## Curve by pump and loss, `sizes.py`

Today
```
floor      3 kW 0.15: nameplate/first  0.94 | -15 C flow  34.7, room if nameplate true  21.0, if first true  21.3
floor      3 kW 0.20: nameplate/first  0.49 | -15 C flow  39.5, room if nameplate true  21.0, if first true  24.6
floor      3 kW 0.25: nameplate/first  0.27 | -15 C flow  44.3, room if nameplate true  21.0, if first true  27.4
floor      5 kW 0.15: nameplate/first  1.57 | -15 C flow  31.7, room if nameplate true  21.0, if first true  19.2
floor      5 kW 0.20: nameplate/first  0.81 | -15 C flow  35.5, room if nameplate true  21.0, if first true  21.8
floor      5 kW 0.25: nameplate/first  0.45 | -15 C flow  39.3, room if nameplate true  21.0, if first true  23.9
floor      5 kW 0.30: nameplate/first  0.38 | -15 C flow  43.1, room if nameplate true  21.0, if first true  24.8
floor      8 kW 0.15: nameplate/first  2.51 | -15 C flow  30.1, room if nameplate true  21.0, if first true  18.0
floor      8 kW 0.20: nameplate/first  1.30 | -15 C flow  33.3, room if nameplate true  21.0, if first true  20.2
floor      8 kW 0.25: nameplate/first  0.73 | -15 C flow  36.5, room if nameplate true  21.0, if first true  21.9
floor      8 kW 0.30: nameplate/first  0.60 | -15 C flow  39.8, room if nameplate true  21.0, if first true  22.5
radiators  3 kW 0.15: nameplate/first  4.58 | -15 C flow  28.3, room if nameplate true  21.0, if first true   6.8
radiators  3 kW 0.20: nameplate/first  3.43 | -15 C flow  30.9, room if nameplate true  21.0, if first true   8.0
radiators  3 kW 0.25: nameplate/first  2.75 | -15 C flow  33.4, room if nameplate true  21.0, if first true   9.3
radiators  5 kW 0.15: nameplate/first  7.63 | -15 C flow  25.4, room if nameplate true  21.0, if first true   5.2
radiators  5 kW 0.20: nameplate/first  5.72 | -15 C flow  26.9, room if nameplate true  21.0, if first true   5.8
radiators  5 kW 0.25: nameplate/first  4.58 | -15 C flow  28.5, room if nameplate true  21.0, if first true   6.5
radiators  5 kW 0.30: nameplate/first  3.81 | -15 C flow  30.0, room if nameplate true  21.0, if first true   7.3
radiators  8 kW 0.15: nameplate/first 12.20 | -15 C flow  23.7, room if nameplate true  21.0, if first true   4.3
radiators  8 kW 0.20: nameplate/first  9.15 | -15 C flow  24.7, room if nameplate true  21.0, if first true   4.6
radiators  8 kW 0.25: nameplate/first  7.32 | -15 C flow  25.7, room if nameplate true  21.0, if first true   5.0
radiators  8 kW 0.30: nameplate/first  6.10 | -15 C flow  26.6, room if nameplate true  21.0, if first true   5.5
```

First figure alone
```
floor      3 kW 0.15: nameplate/first  0.94 | -15 C flow  34.2, room if nameplate true  20.7, if first true  21.0
floor      3 kW 0.20: nameplate/first  0.49 | -15 C flow  34.4, room if nameplate true  17.7, if first true  21.0
floor      3 kW 0.25: nameplate/first  0.27 | -15 C flow  35.3, room if nameplate true  15.6, if first true  21.0
floor      5 kW 0.15: nameplate/first  1.57 | -15 C flow  34.2, room if nameplate true  22.9, if first true  21.0
floor      5 kW 0.20: nameplate/first  0.81 | -15 C flow  34.4, room if nameplate true  20.2, if first true  21.0
floor      5 kW 0.25: nameplate/first  0.45 | -15 C flow  35.3, room if nameplate true  18.3, if first true  21.0
floor      5 kW 0.30: nameplate/first  0.38 | -15 C flow  37.5, room if nameplate true  17.6, if first true  21.0
floor      8 kW 0.15: nameplate/first  2.51 | -15 C flow  34.2, room if nameplate true  24.2, if first true  21.0
floor      8 kW 0.20: nameplate/first  1.30 | -15 C flow  34.4, room if nameplate true  21.8, if first true  21.0
floor      8 kW 0.25: nameplate/first  0.73 | -15 C flow  35.3, room if nameplate true  20.1, if first true  21.0
floor      8 kW 0.30: nameplate/first  0.60 | -15 C flow  37.5, room if nameplate true  19.6, if first true  21.0
radiators  3 kW 0.15: nameplate/first  4.58 | -15 C flow  53.5, room if nameplate true  41.8, if first true  21.0
radiators  3 kW 0.20: nameplate/first  3.43 | -15 C flow  53.9, room if nameplate true  38.9, if first true  21.0
radiators  3 kW 0.25: nameplate/first  2.75 | -15 C flow  54.1, room if nameplate true  36.2, if first true  21.0
radiators  5 kW 0.15: nameplate/first  7.63 | -15 C flow  53.5, room if nameplate true  46.0, if first true  21.0
radiators  5 kW 0.20: nameplate/first  5.72 | -15 C flow  53.9, room if nameplate true  44.0, if first true  21.0
radiators  5 kW 0.25: nameplate/first  4.58 | -15 C flow  54.1, room if nameplate true  42.1, if first true  21.0
radiators  5 kW 0.30: nameplate/first  3.81 | -15 C flow  54.3, room if nameplate true  40.3, if first true  21.0
radiators  8 kW 0.15: nameplate/first 12.20 | -15 C flow  53.5, room if nameplate true  48.6, if first true  21.0
radiators  8 kW 0.20: nameplate/first  9.15 | -15 C flow  53.9, room if nameplate true  47.4, if first true  21.0
radiators  8 kW 0.25: nameplate/first  7.32 | -15 C flow  54.1, room if nameplate true  46.1, if first true  21.0
radiators  8 kW 0.30: nameplate/first  6.10 | -15 C flow  54.3, room if nameplate true  44.8, if first true  21.0
```

New
```
floor      3 kW 0.15: nameplate/first  0.94 | -15 C flow  34.7, room if nameplate true  21.0, if first true  21.3
floor      3 kW 0.20: nameplate/first  0.49 | -15 C flow  39.5, room if nameplate true  21.0, if first true  24.6
floor      3 kW 0.25: nameplate/first  0.27 | -15 C flow  44.3, room if nameplate true  21.0, if first true  27.4
floor      5 kW 0.15: nameplate/first  1.57 | -15 C flow  34.2, room if nameplate true  22.9, if first true  21.0
floor      5 kW 0.20: nameplate/first  0.81 | -15 C flow  35.5, room if nameplate true  21.0, if first true  21.8
floor      5 kW 0.25: nameplate/first  0.45 | -15 C flow  39.3, room if nameplate true  21.0, if first true  23.9
floor      5 kW 0.30: nameplate/first  0.38 | -15 C flow  43.1, room if nameplate true  21.0, if first true  24.8
floor      8 kW 0.15: nameplate/first  2.51 | -15 C flow  34.2, room if nameplate true  24.2, if first true  21.0
floor      8 kW 0.20: nameplate/first  1.30 | -15 C flow  34.4, room if nameplate true  21.8, if first true  21.0
floor      8 kW 0.25: nameplate/first  0.73 | -15 C flow  36.5, room if nameplate true  21.0, if first true  21.9
floor      8 kW 0.30: nameplate/first  0.60 | -15 C flow  39.8, room if nameplate true  21.0, if first true  22.5
radiators  3 kW 0.15: nameplate/first  4.58 | -15 C flow  53.5, room if nameplate true  41.8, if first true  21.0
radiators  3 kW 0.20: nameplate/first  3.43 | -15 C flow  53.9, room if nameplate true  38.9, if first true  21.0
radiators  3 kW 0.25: nameplate/first  2.75 | -15 C flow  54.1, room if nameplate true  36.2, if first true  21.0
radiators  5 kW 0.15: nameplate/first  7.63 | -15 C flow  53.5, room if nameplate true  46.0, if first true  21.0
radiators  5 kW 0.20: nameplate/first  5.72 | -15 C flow  53.9, room if nameplate true  44.0, if first true  21.0
radiators  5 kW 0.25: nameplate/first  4.58 | -15 C flow  54.1, room if nameplate true  42.1, if first true  21.0
radiators  5 kW 0.30: nameplate/first  3.81 | -15 C flow  54.3, room if nameplate true  40.3, if first true  21.0
radiators  8 kW 0.15: nameplate/first 12.20 | -15 C flow  53.5, room if nameplate true  48.6, if first true  21.0
radiators  8 kW 0.20: nameplate/first  9.15 | -15 C flow  53.9, room if nameplate true  47.4, if first true  21.0
radiators  8 kW 0.25: nameplate/first  7.32 | -15 C flow  54.1, room if nameplate true  46.1, if first true  21.0
radiators  8 kW 0.30: nameplate/first  6.10 | -15 C flow  54.3, room if nameplate true  44.8, if first true  21.0
```

## Zone groups, `groups.py`

Today
```
two zones, radiators over radiators  5 kW 0.15: nameplate [0.467, 0.7] first [0.076, 0.076] used [0.467, 0.7] flow -15 C 25.4
two zones, radiators over radiators  3 kW 0.25: nameplate [0.28, 0.42] first [0.127, 0.127] used [0.28, 0.42] flow -15 C 33.5
two zones, radiators over floor      5 kW 0.15: nameplate [0.467, 0.7] first [0.076, 0.254] used [0.467, 0.7] flow -15 C 27.1
two zones, radiators over floor      3 kW 0.25: nameplate [0.28, 0.42] first [0.127, 0.537] used [0.28, 0.42] flow -15 C 36.7
two zones, floor over radiators      5 kW 0.15: nameplate [0.467, 0.7] first [0.266, 0.076] used [0.467, 0.7] flow -15 C 26.5
two zones, floor over radiators      3 kW 0.25: nameplate [0.28, 0.42] first [0.594, 0.127] used [0.28, 0.42] flow -15 C 35.4
two zones, floor over floor          5 kW 0.15: nameplate [0.467, 0.7] first [0.266, 0.254] used [0.467, 0.7] flow -15 C 28.8
two zones, floor over floor          3 kW 0.25: nameplate [0.28, 0.42] first [0.594, 0.537] used [0.28, 0.42] flow -15 C 39.4
```
New
```
two zones, radiators over radiators  5 kW 0.15: nameplate [0.467, 0.7] first [0.076, 0.076] used [0.076, 0.076] flow -15 C 54.3
two zones, radiators over radiators  3 kW 0.25: nameplate [0.28, 0.42] first [0.127, 0.127] used [0.127, 0.127] flow -15 C 55.1
two zones, radiators over floor      5 kW 0.15: nameplate [0.467, 0.7] first [0.076, 0.254] used [0.076, 0.254] flow -15 C 40.3
two zones, radiators over floor      3 kW 0.25: nameplate [0.28, 0.42] first [0.127, 0.537] used [0.127, 0.42] flow -15 C 43.0
two zones, floor over radiators      5 kW 0.15: nameplate [0.467, 0.7] first [0.266, 0.076] used [0.266, 0.076] flow -15 C 40.3
two zones, floor over radiators      3 kW 0.25: nameplate [0.28, 0.42] first [0.594, 0.127] used [0.28, 0.127] flow -15 C 47.7
two zones, floor over floor          5 kW 0.15: nameplate [0.467, 0.7] first [0.266, 0.254] used [0.266, 0.254] flow -15 C 34.2
two zones, floor over floor          3 kW 0.25: nameplate [0.28, 0.42] first [0.594, 0.537] used [0.28, 0.42] flow -15 C 39.4
```

## Whole plans of floors that fit their pump, `null_floor.py`: today, new
```
one zone 3.0 0.2 ed595d62ff75 58.9912   ed595d62ff75 58.9912
one zone 5.0 0.3 8f7de90f5eb3 158.972653   8f7de90f5eb3 158.972653
two floors 3.0 0.2 c0a2f06ae4d4 54.223199   c0a2f06ae4d4 54.223199
two floors 5.0 0.3 1b951b413917 135.077677   1b951b413917 135.077677
```

## Goldens that move, `goldens.py`: cost, baseline, kWh
```
valve_storage: 40.345705 128.742349 50.52 -> 67.130393 148.893154 75.48
valve_storage_flat_prices: 85.895453 107.820204 71.58 -> 91.988152 123.638524 76.66
valve_storage_low_target: 42.072766 128.118135 51.6 -> 67.619766 127.069182 75.78
valve_storage_small_tank: 51.406976 128.184342 60.28 -> 70.236382 147.949643 76.37
valve_storage_smart_write: 39.816656 128.742349 50.04 -> 67.130393 148.893154 75.48
valve_upper_direct_slab: 40.127535 127.762174 50.39 -> 67.134844 172.506058 75.49
wood_coil: 39.22591 143.573512 41.36 -> 61.035282 163.724317 61.93
wood_two_tank: 29.825859 128.742349 37.72 -> 53.607141 148.893154 62.39
wood_two_tank_smart_write: 28.982257 128.742349 37.22 -> 52.68418 148.893154 61.42
```
The other 41 are equal by hash.
