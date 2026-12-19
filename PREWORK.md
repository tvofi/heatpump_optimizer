STATUS: READY

# Pre-work for #4462 (D10-k1-4): unloaded entries' coordinators kept alive by the arbiter's supply wiring

- Base: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main when the branch was cut, 2026-12-19).
- Code head measured: `15fb9afcb8b73f9f5bb2c25ab6b80920c4ef77db`. Only this file changed after it.

## Fix

`pump_arbiter.release` (the unload) now sets `held.wiring = None` after `release_supply(held)`.
`ArbiterState.wiring` holds the coordinator's bound methods, and `arbiter_record.STATES` is weak-keyed
by that coordinator, so a kept wiring pins its own key. The reason is written in two places:
- on the field in `arbiter_record.py`;
- in `SupplyWiring`'s docstring, which said the wiring held "never the coordinator itself" and now
  says the wiring reaches it.

This is the same pattern as `early_cutoff.detach` (#2329).

Alternatives considered:
- Clearing the wiring inside `release_supply`: rejected. `_supply_restored` also calls it while the
  entry stays loaded. A kept wiring there still lets `step_transition` re-cut and stamp `step_cut` at a
  new step until the next `note_supply`, so dropping it would change behaviour outside the unload.
- Popping the coordinator from `STATES` at unload: rejected. The off-restore grace runs `_release_row`
  after `release` and reads and persists the same record through `state_for(coord)`.

## Harness (finder's, run from the baseline export)

`git archive refs/heads/r12pre/find/D10-k1 harness | tar -x -C $EXPORT`, then from the repo root:
`PYTHONPATH=tests/hastub python3 $EXPORT/harness/B_reload_retention.py`
(sha1 `c5452727dd1e491b6844564e519af8e16f8cb599`). Metric: coordinators the gc can still reach after
4 reload cycles of one entry (setup, one applied cycle, unload, grace expiry). Clean = 0.

| tree | applied alive | applied KiB/reload | null alive | null KiB/reload |
|---|---|---|---|---|
| base `346ae68` | 4 | 129 | 0 | 1 |
| head `15fb9af` | 0 | 2 | 0 | 1 |

The null arm runs with no applied cycle, so the wiring is never set. It reads 0 at both ends.
KiB is provisional (it depends on the allocator).

## Class enumeration (fixer.md step 8)

Enumerator: `grep -rn ": WeakKeyDictionary\[.*\] = WeakKeyDictionary()" custom_components/heatpump_optimizer/*.py`
lists the module-level weak-keyed side tables. The census is the harness's gc count, plus the new
check's `weakref` count, taken after the real setup, applied cycle, unload and grace expiry. If any
table written on that path held a value that reaches its key, the coordinator would stay alive. Both
read 0 at the head. Tables not written on that path are not driven, and nothing here claims them
(lens 3 of the finding).

## Tests

- New in `tests/features_actuation.py`, section `D10-k1-4`:
  - The applied cycle followed by unload drops the wiring and frees both reloads' coordinators.
    Committed failing first in `d497dd52ae` (`wired [True, True], dropped [False, False], coordinators alive 2`).
  - Null control: with no applied cycle, the wiring is never set and the coordinators are freed.
- First scoped gate (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68 ./tests/run.sh`, at
  `c17f3fe`, an earlier payment) printed `MODE: SCOPED -- 32 script(s) run, 11 scoped out`. 5 scripts
  went red, and each was repaired at `15fb9af` or is answered below:
  - `structure.py` refused an unrecorded `module_excess_loc` gain (#350), because that payment
    over-paid. Recording a gain means editing a budget file, which the brief forbids, so the
    payment was redone to land flat.
  - `typing_ruler.py` (+1 arg-type) and the `entities.py` stale mark on
    `pump_arbiter.py:_observed RETURN_DEL d7923b87` both came from that payment's `_observed` rewrite,
    now reverted to the base's text.
  - `doc_claims.py`: a test-comment sentence was over 40 words; it was split.
  - `layout.py` and `entities.py` "every tracked file is either measured or deliberately classified"
    are red **only because of PREWORK.md**. `layout.py` at the head with PREWORK.md removed exits 0.
- Re-run at `15fb9af` (PYTHONPATH=tests/hastub, HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python):
  - `features_actuation.py`: rc 0, 208 checks.
  - `structure.py`, `doc_claims.py`, `typing_ruler.py`: rc 0.
  - `entities.py`: `1 of 3238 ENTITY CHECKS FAILED`. The one red is
    `every tracked file is either measured or deliberately classified [... PREWORK.md]`. The ledger
    mark that was stale earlier is no longer reported.

  The other 27 scoped scripts were green in the first run, and the code delta since is one
  docstring plus the revert to base text.

## Mutation proof

`tools/audit/seat/mutant_run.py --list --diff 346ae68...HEAD` draws 1 mutant:

    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2249 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

(`--probe --cmd 'python3 tests/features_actuation.py'`.) Line 2249 is `held.wiring = None`, an added
line, so the list draws STMT_DEL and no LINE_REVERT. There are no survivors.

## Structure and architecture score

- `python3 tests/structure.py`: rc 0. The fix's one line in pump_arbiter.py, which is over
  `MODULE_LOC_LIMIT`, is paid by correcting `SupplyWiring`'s docstring (3 lines -> 2).
  `module_excess_loc` is flat. No `*_budgets.json` was touched.
- `python3 tools/audit/archscore/score.py --diff 346ae68` reads
  `dS -0.0006 WORSENS (inadmissible: coord_footprint 2518->2519)`. The rise is the one statement
  `held.wiring = None` inside `release(coord)`, a function handed the coordinator.
  Payments considered:
  - Moving it into `release_supply`, which is not handed the coordinator: changes `_supply_restored`'s
    behaviour (see Fix).
  - A new helper that takes only `held`: costs `module_excess_loc` lines the module has no headroom
    for.
  - An `unload=` flag on `release_supply`: a boolean mode switch on a shared helper.
  
  This is not a budget raise. `gate.py` passes a rise explained under `## Architecture score`.
  Proposed PR-body line:
  `- coord_footprint 2518 -> 2519: the unload must drop ArbiterState.wiring (the coordinator's bound methods, which pin the weak-keyed STATES record); the one statement sits in release(coord), and moving it into release_supply would change _supply_restored's loaded-entry path.`

## D12 matrix (axes the diff reaches)

The wiring is set on every install by an applied cycle (`note_supply` arms the step tick with or
without a supply switch). The axis is therefore an applied cycle (wiring set) against none (never
set), and both arms are tested and harnessed. Goldens: GOLDEN_MODE=drift against the base, inside
the first scoped gate run.

## What round 12's fixer must still do

1. Re-run fixer.md steps 2-8 against its own merge base if main has moved. That includes the harness
   at both ends, the mutation probe, `structure.py` and archscore.
2. Delete this PREWORK.md before the handoff. It is the only cause of the `layout.py` and
   `entities.py` classification reds.
3. Open the PR from `prework/r12/4462` through `tools/pr/app_push.sh` / `handoff_push.sh`. The body
   carries:
   - `Closes #4462`;
   - `## Figures` (the table and commands above);
   - `## Mutation proof`;
   - the `## Architecture score` line above.
4. Run `tools/pr/prepr.sh` (`PREPR_SKIP_CLOSURES=1`) on the committed tree and answer what it prints.
   That includes `ci_predict.py`, which was not run here: no CI tool was run against GitHub.
