Fix review: merge bd268902860b441c82dda24cbc3c5274774e1a90
bus-nonce: 0a7e427b913ce2765f96b9d111a33ed8

Round 2, delta review (tvofi 2026-11-09): git diff 6fdae36e03 bd26890286 is tests/guard_pins.py only (+25/-4); bd26890286 merges 385b421132 with an empty diff; git diff 6fdae36e03 385b421132 -- custom_components dev tests/mutation_ledger is empty, so round 1's finder-harness figures (m5_sysid.py, sysid_told_keep.py) stand unre-taken. No production delta, so the scope does not widen. Evidence: ev/HEAD.txt names every file.

RESULT prior finding mutation-vacuous resolved: reviewer's driver (ev/mutdrive.sh, round 1's 14 mutants, whole tests/guard_pins.py) at 6fdae36e03 reads residual var dropped SURVIVED and spread guard inf->0 SURVIVED (384/384 pass); at bd26890286 all 14 KILLED, unmutated 387/387 pass. Zero survivors at the head.
RESULT sysid.py:1193 `read_var = quantum_var` is killed by "a 0.02 degC white-noise night the term refuses misses its interval at weight 0" (only that pin fails); sysid.py:1195 `else 0.0` is killed by "a flat room series reads an infinite attenuation" and "a flat room series is refused by the gate's interval" (both fail). ev/named_pins_head.txt.
RESULT null control: no edit, _sysid_noise_pins 0 of 8 fail at the head; whole guard_pins green at both ends (384 and 387). The white pin carries its own null (weight 0 admits the night and its UA misses the no-term interval).
RESULT body refreshed: describes this diff; #3767's dismissal now states the term built and the keep harness restored, the issue open on the refused intercept width and 0/0 told widths; #3769's residual names R11-SEAM-learners roster carries 5, 17 and 18 at handoff/audit-r11-roster 08d5ba88fd, read there and present (moved from carry-3769.json and R11-OUTSIDE-HONEST-DHW-RUNS carries 12 and 14). The d^2/12 floor's non-behaviour on m5_sysid.py is stated in the body.
RESULT merge-tree against origin/main: rc 0 (claim ledger resolved by LEDGER-MERGE).

Note: d2-floor-not-behavioural: round 1's note is now stated in the body's Mutation proof and Forward-carry. Carry: dismissed: resolved at this head, body states it
Note: body-stale: round 1's note; the body now describes this diff. Carry: dismissed: resolved at this head
Note: carry-3767: round 1's note; the dismissal reason is corrected. Carry: dismissed: resolved at this head
Note: carry-3769: round 1's note; the residual is held on R11-SEAM-learners carries 5, 17 and 18, which the reviewer read at 08d5ba88fd; the building part is the orchestrator's. Carry: dismissed: resolved at this head, destination named and verified
Red checks: tests / nightly-status only (not in merge_train.py owed-reds); classify reads WAIT (gate pending, red: none) with closures, coverage, mutation and instrument-self-tests in flight; the gate check's failure is its 'still being judged' placeholder. Card C8 is graded again at post. Carry: dismissed: evidence, not a finding
VERSION, manifest version, notes heading, golden and claim files: untouched in the delta. Carry: dismissed: evidence, not a finding
