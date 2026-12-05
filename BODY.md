Mutation-test debt for `custom_components/heatpump_optimizer/pump_arbiter.py` (R11-MUTPIN-pump-arbiter): lands the one pin the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/pump_arbiter` of 8e608683b4), applied with `mutation_table.apply_drained` against this tree (`changed`: no path main changed since the measured head touches pump_arbiter.py, so the pin re-keyed unchanged), and kills the three sites the box left alive with three new checks in a new span of `tests/features_actuation.py`, the actuation seam script that span homes to (`tests/features.py` is frozen by `dev/audit/harnesses/features_freeze.py`, which refused the first cut that put them there; see `## Friction`). Kill rate 4/4 sites in scope killed and pinned; 0 equivalent, 0 gap. The survivor register row this group owns (`pump_arbiter.py:hold CMP_BOUND 7549b59b`) is the line-1550 site, now pinned, so the row is retired from `tests/mutation_survivors.json` (the rule `record_survivors` applies: a row stays only while its anchor is unpinned). No site moved and no other PR pinned one between the measured head and the merge base: `--list` reads the same four UNPINNED lines at the merge base.

The sites and what each check pins (every one the behaviour at the operator's boundary, driven through the production symbol, no formula re-implemented):
- `hold CMP_BOUND 3e7023db` (`if held.misses[slot] > 1:`): the drain's pin, killed by `tests/guard_pins.py`; re-run here (below).
- `hold CMP_BOUND 7549b59b` (`utc_elapsed_seconds(now, at) < ECHO_GRACE_S`): the echo window is half-open, the boundary `_edited` reads with `>= ECHO_GRACE_S`. Check: a differing mode reading at exactly `ECHO_GRACE_S` after the write is written back through `apply`; one at `ECHO_GRACE_S - 1` is not.
- `_differs CMP_BOUND a7850068` (`abs(observed - value) > SETPOINT_TOLERANCE`): a reading exactly the tolerance from the write is held, the inclusive band `_cut_of` and the misdeclared-indoor bound also read. Two doubles differ by exactly fl(0.3) only when both lie below about 0.5 (the ulp of a larger value is coarser than fl(0.3)'s lowest bit; a search over every 0.1 degC pair from 5.0 to 70.0 found none), so the check calls `_differs` directly with the write at 0.0; a reading 0.5 from it differs. This is the one kill that does not run through `apply`: no set-point the arbiter writes can reach the edge, but the predicate's documented contract can.
- `_leased CMP_BOUND 32ebc689` (`float(room) >= float(planned)`): past the 90-minute DHW-only lease, a room exactly at the plan's temperature keeps hot water (no Heating + DHW write), the pair `block_cold_lease` reads with `<`; a room 0.1 K below is handed Heating + DHW.

D12 combination matrix: n/a, the diff is `tests/features_actuation.py`, four ledger rows under `tests/mutation_ledger/killed_by/` and the survivor record; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction.

## Head

95ab2fe801963b621b7377c91f3a1b85b85a9cc7, merge base 3f27f27d600a4427b574d282377658979ecb700f (= origin/main at 2026-12-05T23:14Z; merge base unchanged since 22:46Z).

## Mutation proof

Killing command (`$CMD`): `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`, the script holding the three new checks and the `killed_by` of their rows. Spec: the three CMP_BOUND rewrites of lines 1497, 1513 and 1550 (`old` widened with context where needed to occur once).

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "$CMD"` at the head:
```
SURVIVED NULL
KILLED L1497_CMP_BOUND
KILLED L1513_CMP_BOUND
KILLED L1550_CMP_BOUND
```
`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --spec <spec> --cmd "$CMD"`: `PROOF L1497_CMP_BOUND`, `PROOF L1513_CMP_BOUND`, `PROOF L1550_CMP_BOUND` (each "killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit"), rc=0. Each also prints `ADVISORY rule C: the mutant edits no line the diff added`: expected, the diff adds tests that pin existing production lines and changes no production line.

The drained pin, `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` with `if held.misses[slot] > 1:` -> `>= 1`: `SURVIVED NULL`, `KILLED L1559_CMP_BOUND`.

## Null control

Alive before: the same three-mutant spec and `$CMD` at the merge base (a detached worktree of origin/main, without the new checks): `SURVIVED NULL`, `SURVIVED L1497_CMP_BOUND`, `SURVIVED L1513_CMP_BOUND`, `SURVIVED L1550_CMP_BOUND`; the box run also read all three alive under every closure driver (`seats/pump_arbiter/drain.log`). Unmutated head: `tests/features_actuation.py` prints `ALL 108 FEATURE CHECKS (ACTUATION SEAM) PASSED`, rc=0, and the NULL mutant survived at both ends. Each new check carries its own comparator arm that reads the other way on the unmutated tree (one second inside the window: no write; 0.5 from the write: differs; 0.1 K below the plan: released), so none passes by asserting a constant.

## Figures

- pump_arbiter.py unpinned sites, merge base 4 -> head 0: for each operator in `mutation_table.LISTED`, `python3 tests/mutation_table.py --list <OP> | grep -c 'UNPINNED custom_components/heatpump_optimizer/pump_arbiter.py:'`; CMP_BOUND reads 4 -> 0, BOOLOP, CLAMP_DROP, CONST, GUARD_OFF, RAISE_DEL and RETURN_DEL read 0 at both ends. The null control for the count is the base reading of 4, which a rule missing the sites would read as 0.
- Kill rate: 4 killed / 4 in scope; equivalent 0; gap 0 (sites in scope = the merge base's UNPINNED pump_arbiter.py rows of `--list` over every LISTED operator).
- Survivor rows for pump_arbiter.py: `grep -c heatpump_optimizer/pump_arbiter.py tests/mutation_survivors.json` reads 1 at the merge base, 0 at the head; `ls tests/mutation_ledger/survivor_triage/pump_arbiter.py | wc -l` reads 12 at both ends: earlier verdicts on other sites, none added or changed here.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/features_actuation.py` `ALL 108 FEATURE CHECKS (ACTUATION SEAM) PASSED`, rc=0; `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, rc=0; `tests/doc_claims.py` `ALL 449 checks PASSED`, rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

- features-freeze: unclear: the mutpin brief says to pin "in the driver script that owns that behaviour", and the drain's driver list and every existing `_leased`/`hold` killed_by row name `tests/features.py`, which `dev/audit/harnesses/features_freeze.py` forbids growing. The first cut (3ba5aa31c7) grew it by 58 lines; `tools/pr/prepr.sh`'s ci-predict step read it clean ("no closures, fast, governance or instrument red predicted"), and only `tests/entities.py`'s freeze check, about 15 minutes into the run, refused it, where `features_freeze.tree_refusals()` answers in under a second. A later mutpin seat pins new checks in the `tests/features_<seam>.py` script the span homes to, never in `tests/features.py`. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
