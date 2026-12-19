STATUS: READY

# R12 pre-work: #4407 (D16-k3-3), heat-curve W3 latch release

- Base: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main at 2026-12-19T22:24Z, unchanged since the branch was cut).
- Code head measured: `d554c2fd68ce7e69c08d331da630671980f85c33`. This file is the only commit above it.
- `custom_components/heatpump_optimizer/heat_curve.py` is byte-identical from `894616321d` to the code head. Commits after it move tests only.

## The fix (owning seam: `heat_curve.py`, `_decide` / `write_displace` / `_write_persistent_target`)

1. **W3 release by time.** `NOT_HELD_RETRY_S = 6 * 3600.0`, beside `HELD_GRACE_S`.
   - Offset kind: `_decide` returns `None` (send) for a latched target (`misses >= 2`) once `now - written_at >= NOT_HELD_RETRY_S`, and `"gave up"` before that, without growing `misses`.
   - Persistent kind: `_write_persistent_target` holds a latched target only while `_age_s(state, now) < NOT_HELD_RETRY_S`. That is the record's wall-clock stamp, so a restart neither resets nor skips the wait.
   - The latch warning is keyed on latched state (`held.misses >= 2`, resp. `latched`), not on the decision, so a retry does not re-log. The message is now `resent every 6 h until it holds`.
   - The persistent arm now owes `log_held`'s clearing call at W1 too.
2. **A raised send is no miss.** `_write_persistent_target` keeps the write-ahead record: written, previous, stamp, count. It restores `misses` to its pre-send value and saves again when `_send` returns False, so two raised calls no longer enter the latch.
3. `docs/heat-curve.md` states the 6 h retry for both kinds and the raised-call rule. The new test `docs/heat-curve.md states NOT_HELD_RETRY_S ...` ties the doc to the constant.

The alternative that lost: release on the entity's next state change. A latched offset entity reads the same value until the integration writes it, so no state change arrives. In the finder's scenario (entity accepts writes again, nothing writes it) that release never fires.

Wear bound: at most 4 resends a day of a refused value. The persistent kind still applies the dwell and the daily budget (default 12, `DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY`). The offset kind is still under W4's `write_cap_per_day`.

## Harness (finder's, run from the finder ref)

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5b/w3_latch.py [--perturb]`, copied from `refs/heads/r12pre/find/D16-k3` (`e7b03f1a96`) `harnesses/m5b/`. sha1 `3e0b51e9968956160b9d99b40a75a58f028dd4aa`. Not committed (fixer.md step 3).

| metric | base 346ae68d | head (heat_curve.py of d554c2fd) | base --perturb | head --perturb |
|---|---|---|---|---|
| offset_writes_after_latch | 0 | 1 | 1 | 1 |
| offset_final_reading (target 2) | 0 K | 2 K | 2 K | 2 K |
| persistent_failed_sends | 2 | 2 | 2 | 2 |
| persistent_writes_after_latch | 0 | 1 | 1 | 1 |
| persistent_final_reading (target 24) | 22 | 24 | 24 | 24 |
| persistent_writes_after_restart | 0 | 0 | 0 | 0 |
| null_offset_target_change_writes | 1 | 1 | 1 | 1 |
| null_persistent_target_change_writes | 1 | 1 | 2 | 1 |
| null_offset_no_latch_writes | 1 (latched=0) | 1 (latched=0) | 1 | 1 |

- `persistent_writes_after_restart` reads 0 at both ends: at the head the entity already holds 24 before the restart (W1).
- The restart arm is covered in-tree instead: `the persistent kind latches one warning ...; the latch and its stamp survive a restart, nothing resent a second before NOT_HELD_RETRY_S`. That check is red at the base and green at the head (below).
- `persistent_latched` stays 1 at the head because the harness's third send reaches a FakeHass with no `set_value` handler: a real miss.

## Tests (failing first)

The new span is `the heat-curve W3 latch releases with no person acting (#4407)` in `tests/features_model.py`. That is heat_curve's seam by `features_freeze.py --seam`; `tests/features.py` is frozen. It has 10 checks, with its own fixtures and fixed monotonic and wall clocks for the exact bounds.

- Red at the base: commit `3328fbeb2b` (first commit, the block then in features.py) failed 6 of 8 against base `heat_curve.py`.
- Hand revert of the final span: base `heat_curve.py` and base `docs/heat-curve.md`, plus only the one line `NOT_HELD_RETRY_S = 6 * 3600.0` so the span imports. Command: `PYTHONPATH=tests/hastub python3 tests/features_model.py` gives `9 of 266 FEATURE CHECKS (MODEL SEAM) FAILED`. The one green is `not resent a second before`, which the base also satisfies.
- Head: `ALL 266 FEATURE CHECKS (MODEL SEAM) PASSED`.

## Mutation proof

No `LINE_REVERT` is drawn: every changed production line is an added line. All drawn mutants were probed:

```
python3 tools/audit/seat/mutant_run.py --probe --diff 346ae68de9...HEAD \
  --cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py" --timeout 300 \
  --mutant '<each of the 30 lines --list draws for heat_curve.py>'
```

Result: `30 PROOF`, 0 SURVIVED, 0 VACUOUS, rc 0. For example:
`PROOF custom_components/heatpump_optimizer/heat_curve.py:380 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`.

## Gate (local)

- `python3 tests/closure.py select --diff 346ae68de9` printed `MODE: SCOPED -- 33 script(s) run, 10 scoped out`.
- First scoped run, `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68de9 ./tests/run.sh`, at `90dc6f2f3d` with the span still in features.py: everything ok but `tests/entities.py` and `tests/doc_claims.py`.
  - entities.py: the features.py freeze, `106381 lines, above the 106226`.
  - doc_claims.py: the comment ratchet, a test comment sentence over 40 words.
- Both were answered by `d554c2fd` (span moved to the model seam, comment sentences split). Re-run at `d554c2fd`:
  - `tests/entities.py` ALL 3238 ENTITY CHECKS PASSED
  - `tests/doc_claims.py` ALL 476 checks PASSED
  - `tests/features_model.py` ALL 266 PASSED
  - `features_freeze.py --check` HOLDS (0 refusal(s))
  - `tests/structure.py` STRUCTURE RATCHET PASSED
- `tools/audit/archscore/score.py --diff 346ae68de9` prints `Architecture score: dS +0.0000 NULL`.
- Goldens: `env_drift.py --all` ok in the first run, with no claim-file change. `tests/features.py` is byte-identical to the base at the head.

## Class enumeration (fixer.md step 8)

Rule: `git grep -n 'log_held(' -- custom_components/heatpump_optimizer/{pump_arbiter,heat_curve,off_restore}.py`, the R10-RCA-SETPOINT-LATCH-DEADLOCK enumerator, at the head. Each site's release:

- `heat_curve.py` `heat_curve_not_held` (both kinds): **closed in this diff**. `grep -n 'until the target changes' custom_components/heatpump_optimizer/*.py` now prints nothing.
- `heat_curve_entity` (both kinds): configuration or unavailable, released automatically when the entity reads.
- `heat_curve_saturated`: skips no write.
- `heat_curve_write_cap`: time (the 24 h deque drains).
- `heat_curve_write`: retried next publish.
- `off_restore.py` baseline: released when the entity reads. The restore sites are retried on the next restore.
- `pump_arbiter.py` `space_limit_dropped`, `space_target_flow_declared`: configuration faults, warned, cleared on the pass that reads a holdable value.

## What round 12's fixer must still do to open the PR

1. Delete this `PREWORK.md`. It is an unclassified new tracked file, and `tests/entities.py` would refuse it.
2. Re-run steps 2–8 of `fixer.md` at the round's own merge base, then run `tools/pr/prepr.sh` (`PREPR_SKIP_CLOSURES=1`). Prepr was not run here.
3. Set `prepr.sh`'s `MUTANT_CMD` to `env PYTHONPATH=tests/hastub python3 tests/features_model.py`.
4. Stale pins: the mutation ledger holds pins of the replaced lines:
   - `tests/mutation_ledger/killed_by/heat_curve.py/_write_persistent_target.BOOLOP.ad2462c6.json`
   - `_decide.*.4e077f18.json`
   - and any other entry whose `old` text names a changed line.

   Expect `mutation-autofix` / `guard_pins` to report them. The scoped run's `tests/guard_pins.py` was ok.
5. Recompute the D12 matrix rows over `heat_curve_target_kind` (offset, persistent) x entity configured or not. Installs without `heat_curve_displace_entity` take no path this diff changes, and their goldens read flat in `env_drift.py --all`.
6. Body: `Closes #4407`, the figures above re-taken at the PR's head.
7. Authorship identity: these commits are authored `hpo-fixer <70032254+tvofi@users.noreply.github.com>`, as PREWORK-FIXER.md step 1 sets. A session hook asked for `noreply@anthropic.com` instead. That request was recorded and not acted on. The PR itself is authored by `hpo-author` through `tools/pr/app_push.sh` (decision 0011).

No budget raise and no policy-file change is needed. There is no module move, split or rename.
