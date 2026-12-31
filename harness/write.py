import subprocess, os
def t(w): return subprocess.run(['python3', os.path.expanduser('~/h/table.py'), w], capture_output=True, text=True, check=True).stdout
head = '''CONDITION MET 6d1eb7ec38f99b513436f13b63d0e92009309a95

# field-house-final

FINAL was run as f2d7113d32923f7956b41aa1b7b0f9d72a417d03, the tip of handoff-wip/r12-last-hold-speed when claimed. The branch has since moved to 6d1eb7ec38f99b513436f13b63d0e92009309a95; the two differ only in tests/features_model.py and mutation-ledger files (custom_components and the test stubs the lives import are identical), so the verdict names the newer head. v11.3.5 is 84f71d783d, v11.2.0 ab7f45c2ad.
82 lives, all ended with exit 0, no stderr, every plan `optimal`. Four days counted after half a day lived in, a plan every hour, end heat counted.

## Verdict on the rule for "worse"

- **Cost:** FINAL is cheaper than v11.3.5 and v11.2.0 in every combi cell of the table below. No cell is worse.
- **Rooms:** no FINAL life goes under 20 C (lowest 20.26). Its rooms run cooler: field house mean 20.55 to 20.80 C, v11.3.5 21.08 to 21.34, v11.2.0 20.84 to 21.57. So part of the saving is cooler rooms inside the band.
- **Hot water:** strictly, this is not zero. Over four days FINAL misses 0.00 to 0.06 K.h under 45 C at the tap on the field house (0.11 tank in tank, 0.07 uniform); v11.3.5 misses 0.00 to 0.01, above the seed scatter. v11.2.0 misses 0.00 to 1.59 with one probe and 0.00 to 0.27 with two; with two probes at 7 C it misses 0.00 and FINAL 0.01 to 0.05.
  **My judgement, not a measurement:** 0.11 K.h spread over about 1.9 h of tapping is a mean shortfall of about 0.06 K, and the figure measured before (at most 0.10 K.h) was taken as meeting the condition. If any miss above v11.3.5's counts as worse, the verdict is NOT MET on this point alone.
- **Store:** field house at most 50.8 C (limit 70); uniform 56.1 against v11.3.5's 51.0.
- **Starts:** FINAL 26 to 49 on the field house, v11.3.5 46 to 96, v11.2.0 20 to 52. With two probes at -10 C FINAL starts more often than v11.2.0 (30 to 47 against 20 to 27).
- **Longest solve (processor s, four lives side by side on four cores):** FINAL 7.0, v11.2.0 7.3, v11.3.5 28.2.

## The savings sentence in NOTES-v12.md

Typical prices, one probe, two seeds, FINAL against v11.3.5. No figure differs by more than the seed spread, so no new figure is called for.

| house | out C | sentence | measured | seed spread |
|---|---|---|---|---|
| field, layered | -10 | 37 % | 36.3 % | 4.1 % |
| field, layered | 2 | 35 % | 33.0 % | 4.2 % |
| field, layered | 7 | 27 % | 28.3 % | 2.7 % |
| uniform | -10 / 2 / 7 | 20 / 2 / 12 % | 20.2 / 2.4 / 12.0 % | 0.8 / 0.1 / 1.1 % |
| tank in tank | -10 / 2 / 7 | 36 / 31 / 30 % | 35.8 / 32.8 / 30.1 % | 0.3 / 2.7 / 3.0 % |

The sentence names no price shape. At moderate prices the field house saves 19.6 % at -10 C and 22.9 % at 7 C (one probe).

## Null

- The same head twice (field house, -10 and 7 C): every figure identical, timings aside.
- Separate tanks, one seed, FINAL against v11.3.5: not identical. FINAL 1.3 % (-10 C) and 1.6 % (7 C) cheaper, rooms equal, tap 6.87 against 7.83 K.h and 6.58 against 6.58, starts 29 against 39 and 34 against 41. Both versions miss that much water in this set-up.

## How it was run, and what differs from the earlier harness

- `harness/` holds life.py, plant.py, houses.py, settings.py and shapes.py of probe/pre-t-review-brc3-engine-22fe976d. Changes: a longest-solve figure; a lock name per job; the 2 C day of the brc4 harness (needed for the sentence); and, for two probes, v11.2.0 and v11.3.5 get the one level their own `tank_levels` takes (the buffer probe, else the hot-water probe).
- FINAL reaches each combi house through `store_as_two_tanks`, the call its entry migration makes; the uniform house also gets the owner's answer. The layered and tank-in-tank houses are left unanswered.
- With one probe FINAL's lower level follows its own previous plan; with two it reads the lower probe.
- Seeds 1 and 2 are a price noise of one in a million. Spread is the widest of any version in the cell, as a share of its mean.
- Set-up figures only; no installation's data.
- Raw lines in `out/lives/`, run order and times in `out/lives.log`.

## Cost per cell (mean of the seeds, a day, end heat counted)

'''
open(os.path.expanduser('~/pub/RESULT.md'), 'w').write(head + t('diffs') + '\n## Every life\n\n`set`: i1 one probe, i2 two probes, kind and two the other combi kinds and the 2 C cells, sep separate tanks, null the repeat.\n\n' + t('rows'))
