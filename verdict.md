Fix review: blocked 28028f372e787f698fe291b7a56f96605712d674 class-open: custom_components/heatpump_optimizer/heat_curve.py:629 _write_persistent_target

bus-nonce: 10589410fecffb8f0fe047c637a9d469

First review round of this PR, measured at 28028f372e787f698fe291b7a56f96605712d674, merge base `c2f41ca8ac`.

## Block

1. **`publish` still answers True for a displace that was never sent (`heat_curve.py:629`, persistent kind).** The exit this PR adds for an entity that drops out while the arm saves returns False without setting `held.send_failed`. `publish` discards the arm's answer and reads only that flag, so it answers True, the coordinator records the payload as sent, and `already_sent` suppresses the next step boundary although the entity is back. The offset kind takes the same dropout through `_send`, which sets the flag, and recovers. This is the class of #4406 and #4744 (a write booked as landed that was not), on a line of this diff, and the body does not disposition it. `publish`'s own docstring promises a retry at the next boundary.

   `ev/probe_publish_dropout.py` (reviewer-built, not the finder's), `publish` answers and sends at the next boundary:

   | arm | head | head plus the one line below |
   |---|---|---|
   | offset, dropout | [False, True], 1 | [False, True], 1 |
   | persistent, dropout | [True], 0 | [False, True], 1 |
   | both kinds, no dropout (null) | [True], 0 | [True], 0 |
   | persistent, the call raises | [False, True], 0 (the dwell holds it) | same |

   The line: `state_for(entry).send_failed = True` before that `return False`. The effect lasts until the next cycle, which publishes unconditionally. The existing dropout check (`tests/features_model.py:6242`) calls `write_persistent` and `write_displace` directly, so it cannot see this; the fix owes a check on `publish`'s answer, or on the boundary resend, for both kinds.

2. **harness: class-rule-missing.** #4499, #4400, #4409 and #4589 each state more than one seam, and the body names no command that enumerates them, nor a disposition per returned seam under `## Figures` (`fixer.md` step 8). The approved design note has the commands (section 4-5: `enumerate.py d1-excepts`, `git grep services\.async_call`, `git grep register_consumer`, `enumerate.py d12-cells`). I ran the first three (`ev/enum_*.txt`). Among the actuator writers they reach, the one per-attempt failure log I found left in place is `circulation.command`, which the body already routes on. A body edit settles this item.

## Findings

- `tools/audit/seat/review_packet.py:367` passes unstripped `git rev-parse` output to `Path`, so `render` creates a directory named `.git` plus a newline in the checkout, holding `hpo-unread.json`, and the unread counts never land in the git directory. Not this PR's code. Carry: dismissed: outside this diff and reported here to the orchestrator, a one-line strip in the instrument

## Evidence

- Merge: `git merge-tree --write-tree origin/main` exits 0 against `a1e6856484`. `VERSION`, the manifest, the notes and `tests/golden` are untouched; `env_drift.py --claims-only` ok.
- Stress condition: `refs/heads/probe/r12-stress-main` does not exist on origin, so there is no HOST reading for this head. The stand-in (`ciproxy/4854-28028f37`) reads FAIL on CPU-cost bounds: `stress.py` 68.90x in the gate and 76.60x alone against 68.54x; `harness_headers.py` failed in the gate and passed alone. It ran no control at main. Unresolved, and on its own enough to withhold `merge`.
- CI: `classify` last read WAIT (`gate` pending); log in `ev/classify.log`. `tests / mutation` is red on 37 added unpinned sites, exactly the 37 the body lists.
- Finders' harnesses, main then head, all as the body states: `c_values` 2/2 to 0/0 (`solve_fail_runout` 2 at both); `failed_cycle_no_handback` 0/0 to 1/1, null 0; `b_stale_displace` 12 to 0; `restore_matrix` 3 to 0, 3 to 0, 45 to 70 Hz, 2 to 1; `m3_retry` 45/45/15/15 to 15/15/1/1; `m3_resolve` 11 to 2; `w3_latch` 0/0 to 1/1; log floods 12/6/6 to 2/1/1 and 96/96 to 1/1; `k3_B_ecl_attrs` 6 to 0.
- Reviewer's mutants: 14 of 14 killed, null surviving in each run (`ev/mut_*.log`, `ev/spec_*.json`).
- Null control, head tests over the merge base's production code: `features_cycle` 3 fail then stops at `_async_hand_back`; `features_actuation` 14 of 222; `features_model` 10 of 344 with `NOT_HELD_RETRY_S` supplied, where the body says 11. Not reconciled; paperwork.
- Test scripts at the head: `features_cycle` 9 of 9, `features_actuation` 222 of 222, `features_model` 344 of 344; `structure.py` and the features freeze pass; class ratchet at its record.
- `features_plan` at the head: 365 of 365, rc 0, 1401 s on this shared box (`ev/features_plan.head.log`).
- Architecture score re-derived at the merge base and at `7aaeca63f4`: dS -0.0063, as the body states.
- Not run here: `features.py`, `entities.py` and `arch_score.py`; the stand-in ran them and names no failure in them.
