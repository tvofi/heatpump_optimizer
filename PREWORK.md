STATUS: READY

# Pre-work for #4462 (D10-k1-4): unloaded entries' coordinators kept alive by the arbiter's supply wiring

- Base: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main when the branch was cut, 2026-12-19).
- Code head measured: `c17f3fe1cf031c703946f33444a89036a8ba706d`. Only this file was added after it.

## Fix

`pump_arbiter.release` (the unload) now sets `held.wiring = None` after `release_supply(held)`.
`ArbiterState.wiring` holds the coordinator's bound methods, and `arbiter_record.STATES` is
weak-keyed by that coordinator, so a kept wiring pins its own key. The reason is written on the field
in `arbiter_record.py`. This is the same pattern as `early_cutoff.detach` (#2329).

Alternatives considered:
- Clearing the wiring inside `release_supply`: rejected. `_supply_restored` also calls it while the
  entry is loaded. A kept wiring there still lets `step_transition` re-cut and stamp `step_cut` at a new
  step until the next `note_supply`, so dropping it would change behaviour outside the unload.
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
| head `c17f3fe` | 0 | 4 | 0 | 1 |

The null arm runs with no applied cycle, so the wiring is never set. It reads 0 at both ends.
KiB is provisional (it depends on the allocator).

## Class enumeration (fixer.md step 8)

Enumerator: `grep -rn ": WeakKeyDictionary\[.*\] = WeakKeyDictionary()" custom_components/heatpump_optimizer/*.py`
lists the module-level weak-keyed side tables. The census is the harness's gc count, plus the new
check's `weakref` count, taken after the real setup, applied cycle, unload and grace expiry. If any
table written on that path held a value that reaches its key, the coordinator would stay alive. Both
read 0 at the head. Tables not written on that path are not driven, and nothing here claims them.

## Tests

- New in `tests/features_actuation.py`, section `D10-k1-4`:
  - The applied cycle followed by unload drops the wiring and frees both reloads' coordinators.
    Committed failing first in `d497dd52ae` (`wired [True, True], dropped [False, False], coordinators alive 2`).
  - Null control: with no applied cycle, the wiring is never set and the coordinators are freed.
  - A value pin on `_observed(inp, "silent")`: the switch reads on/off/unavailable/absent, and a
    binary sensor is no slot. This pin covers the payment below.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: ALL 209 PASSED at the head.
- Scoped gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68 ./tests/run.sh` printed
  `MODE: SCOPED -- 32 script(s) run, 11 scoped out`. Result: GATE_RESULT_PLACEHOLDER

## Mutation proof

`tools/audit/seat/mutant_run.py --list --diff 346ae68...HEAD` draws 3 mutants. Each was run with
`--probe --cmd 'python3 tests/features_actuation.py'` (PYTHONPATH=tests/hastub):

    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2246 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1520 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1520 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

Line 2246 is `held.wiring = None`, an added line, so the list draws STMT_DEL and no LINE_REVERT.
The first probe at commit `db48f3c961` (line 2252) was also killed. No survivors.

## Structure and architecture score

- `python3 tests/structure.py`: no FAIL. The fix alone read `module_excess_loc` +3, because
  pump_arbiter.py is over `MODULE_LOC_LIMIT`. It is paid in the same module:
  - the comment moved to `arbiter_record.py`, which is under the limit;
  - `_observed`'s silent branch became `{"on": True, "off": False}.get(raw)`, with identical results
    (pinned above).
  
  Net: `module_excess_loc` 21492 -> 21489 (gain, not re-recorded; no `*_budgets.json` touched).
- `python3 tools/audit/archscore/score.py --diff 346ae68` reads
  `dS -0.0006 WORSENS (inadmissible: coord_footprint 2518->2519)`. The rise is the one statement
  `held.wiring = None` inside `release(coord)`, a function handed the coordinator.
  Payments considered:
  - Moving it into `release_supply`, which is not handed the coordinator: changes `_supply_restored`'s
    behaviour (see Fix).
  - A new `held`-only helper: costs `module_excess_loc` more lines than the headroom paid, for no
    design gain.
  - An `unload=` flag on `release_supply`: a boolean mode switch on a shared helper, harder to read
    than one statement.
  
  This is not a budget raise. `gate.py` passes a rise explained under `## Architecture score`.
  Proposed PR-body line:
  `- coord_footprint 2518 -> 2519: the unload must drop ArbiterState.wiring (the coordinator's bound methods, which pin the weak-keyed STATES record); the one statement sits in release(coord), and moving it into release_supply would change _supply_restored's loaded-entry path.`

## D12 matrix (axes the diff reaches)

- Applied plan cycle (wiring set) vs none (never set): both arms tested and harnessed.
- Capacity-limited entity for the silent slot: a switch (on/off/unavailable), absent, or a binary
  sensor: every row tested by the value pin.
- Goldens: GOLDEN_MODE=drift against the base inside the scoped gate (above).

## What round 12's fixer must still do

1. Re-run fixer.md steps 2-8 against its own merge base if main has moved. That includes the harness
   at both ends, the mutation probes, `structure.py` and archscore.
2. Open the PR from `prework/r12/4462` through `tools/pr/app_push.sh` / `handoff_push.sh`.
   - The body carries `Closes #4462`, `## Figures` (the table and commands above), `## Mutation proof`,
     and the `## Architecture score` line above.
   - Delete this PREWORK.md, which is not classified for the closure, before the handoff.
3. Run `tools/pr/prepr.sh` (`PREPR_SKIP_CLOSURES=1`) on the committed tree and answer what it prints.
   That includes `ci_predict.py` (not run here; no CI tool was run against GitHub).
4. Lens 3 of the finding notes the other side tables were not driven on paths other than
   setup / apply / unload. They stay outside this fix, which claims nothing about them.
