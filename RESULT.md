DONE: four reds repaired, all checks asked for are green at the head
Head: 9e0e1697e44ccbc84a8b5af4095840bd53213c43 on refs/heads/handoff-wip/r12-m2-three-reds, four commits on 960fe257160de808328b51f3c9435e398dc3452e. No budget raised.

## What was wrong
1. Learners reset, `buffer_tank_volume_anchor` left behind: THE CHECK was wrong (e1d9efef9e).
   The key is the configured tank volume the stored rate was fitted against. It is written from the settings at each save, like the COP and solar anchors the
   check already lists as facts. It is not learned, so the reset keeps it.
   What a user sees (tank 500 L, rate learned to 0.6 from 40 samples; the rate then in force, always with 0 samples):

   | after | hand-set 0.9 | no hand-set rate |
   |---|---|---|
   | reset | 0.9 | 0.163 (the 500 L default) |
   | reset, then restart | 0.9 | 0.163 |
   | reset, then tank changed to 100 L | 0.9 | 0.279 (the 100 L default) |
   | tank changed to 100 L, no reset | 0.9 | 0.279 |

   A restart without a reset keeps the learned 0.6 and its 40 samples in both columns. The hand-set rate lives in the entry's options, so a learners reset does not reach it.
   A new check drives this.
2. Wood-tank probe wording: THE CHECK was old (5ba71fae67). The new text is true: with the top probe alone, or the bottom probe alone, the entry is valid; with
   neither it is not. The check follows the text and a new check pins "either".
3. Registry (d): THE CHECK was old (9e0e1697e4). Brought by a0ecb90f99, which is already inside 3321d46ddb: it moved the save into the loop, on purpose (S0 review,
   finding 4), so a pass cut short does not repeat a restore that already landed.
   Saves measured per pass with two consumers: idle | both restores fail | fail again | both land | next pass
   - e6494df9f1, main dfbf802919, 3b83a55e44: 0 0 0 1 0
   - a0ecb90f99, 3321d46ddb, 960fe25716:      0 0 0 2 0
   So there is no save on each cycle and no needless wear: one save per restore that landed. The product stays; its docstring now says when it saves.
4. Added by the inbox NOTE: tests/class_ratchet.py, N-silent-zero 53 over 52: THE CODE is repaired (c3f3c72f4e, its own commit). ValveCurveShift.loop_ready answers an unset
   warm-up in its own branch. No behaviour change: 16384 stop/start sequences give the same answers and state before and after. The recorded number is untouched.

## Red before, green after, mutants
Checks 1-3 were run as a slice of tests/features.py (each check with the statements it depends on): all three red at 960fe25716, green at the repair.
| mutant | result |
|---|---|
| the reset also drops buffer_tank_volume_anchor | killed, check 1 ("facts lost") |
| requirement text back to "top probe" | killed, check 2 |
| save on every pass | killed, check 3: (1, 3, 1) |
| save once after the loop (the old form) | killed, check 3: (0, 1, 0) |
| loop_ready: CMP_BOUND and both GUARD_OFF sites | killed by guard_pins.py, pinned in the ledger |
class_ratchet.py: rc 1 (failed=1) at 960fe25716, rc 0 (failed=0) with the repair.

## Whole scripts at the head (rc, last line)
- features rc=0 | ALL 6442 FEATURE CHECKS PASSED (at 960fe25716: rc=1 | 3 of 6440 FEATURE CHECKS FAILED, the three above)
- guard_pins rc=0 | ALL 1092 GUARD PIN CHECKS PASSED
- comment_ratchet rc=0 | comment_ratchet: OK
- structure rc=0 | STRUCTURE RATCHET PASSED
- features_model rc=0 | ALL 1167 FEATURE CHECKS (MODEL SEAM) PASSED
- class_ratchet rc=0 | RESULT classes=27 controls_run=25 void=1 failed=0
- mutation_table rc=0 | MUTATION TABLE PASSED (empty pool)
- env_drift --claims-only rc=0 | claims hygiene: origin/main ok
- closure no-copies rc=0 | closure: no test file defines a symbol production also defines
- entities (not asked for): still running; an earlier try was cut by a time limit of mine

## Not run
The full suite, stress.py, replay.py, prepr.sh. No pull request was opened, as ordered.
