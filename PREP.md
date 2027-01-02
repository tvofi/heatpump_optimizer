INCOMPLETE: usable as it stands. M = measured at main 33fe6194ce, R = read there, W = written here and NOT run
# R13-AUDIT-UNIVERSE, prepared for the builder
Branch heads read: write-door-wip e36625c888, hold-ledger-wip 52a3883b39 (stacked on it), settings-table-wip 76ab98b615, checks-say-red-wip 9266947df5, measures-honest b8605d7d6b,
number-door-wip d56d3db156, ha-rules ea9b43c2ed, severity-text a964df2d15, policy-standin e6bae18a88.

## Order and waits
| part | items | waits for |
|---|---|---|
| A | band_model_gap; D14-s2-04, D14-s2-74, E13-RULE-LINK (bugclasses.json); D14-s2-75 (p2_fact_twice.py); D1-s1-74 (enumerate.py) | nothing |
| B | D16-s1-05, D16-s2-03, D16-s1-04, D16-s1-78 | R13-WRITE-DOOR, R13-HOLD-LEDGER: both edit enumerate.py, product_reads.py and operation_runner.py, and close none of the four |
| C | D12-s2-05, D12-s3-76, D12-s1-73 | R13-SETTINGS-TABLE: it moves the rows `flow_slots` reads, and the axis `file` in objective.json, to setting_ranges.py |
| D | D14-s3-01, E13-D12-LEDGER, E13-D16-LEDGER | R13-FINDER-RECORDS (judge records, and the scripts the ledger rows cite); then B and C, which re-cut the universe the rows name |
| E | severity fields in the schema, the uncrossed levels | R13-SEVERITY-TEXT; audit-verify.js is also R13-AUDIT-PLAN-PERMANENT's file |
The group's `files` list lacks: tools/audit/classes/p2_fact_twice.py, tools/audit/operation_runner.py, tools/audit/check_scopes.py, dev/audit/config/finding.schema.json, dev/audit/config/class_ratchet.json,
.claude/workflows/audit-find.js, .claude/workflows/audit-verify.js, dev/governance/dimensions/D1, D2, D4, D12 and D16.md, tests/card.mjs, dev/audit/rounds/round13/product-reads/.

## Part A
**E13-T-band_model_gap.** R: `thresholds.band_model_gap.value` is null. Set 0.2, keep the unit "share of C_real, per cell", mark it provisional. Its one reader is tools/audit/regret_oracle.py (:78-85, `undecided` while null); R: this is no one-line edit. Arm :672 of its self-test (`an examined row carries its band`) runs the grid on this tree and expects `band=undecided (thresholds.band_model_gap is null)`, so 0.2 alone reddens it: put there, in the same commit, the word the run then prints (`inside` or `outside`). Arm :728 hands None in itself and stays. Control: the grid read prints regret 0.0201 before and after.
**D14-s2-74** (open). M: `N-objective-as-money`, `N-orphan-doc` and, beyond the finding, `N-instrument-locator` stand in class_ratchet.json with count 0 and `gate_self_test: true`, and in bugclasses.json as `status: open, detector: null, barrier: null`.
Fix, one owner (the ratchet): give all three entries the ratchet command as detector, the ratchet as barrier and the status that follows, in ONE commit, then `fold_ledger.py refresh` (`trigger` follows the status).
Trap: checks-say-red adds OPEN-WITH-DETECTOR, which refuses an `open` class that names a detector. Failing arm (W): `check` prints `RATCHETED-OPEN: <class>` for a class counted in class_ratchet.json whose status is `open`; on the tree today it names these three (M).
Residual texts (N-finally-return 1, N-staleness 18, N-step-grid 1, N-swallowed-failure 54, N-untracked-task 9) stand against 0, 14, 0, 53, 2 in the ratchet: take the number out of the text and name the ratchet entry.
**D14-s2-04** (open). R: the three detector texts are unchanged. M: `python3 -I tools/ci/selftest_scope.py check` (R10-SELFTEST-TABLE-SHRINK, R11-SELFTEST-TABLE-ADDITIONS) exits 2 on its usage: it needs `--traces`.
I4's `node tools/policy/agreement.mjs` printed nothing in 20 s on a loaded machine (stopped, so not decided here; the finder: it needs `--py-json` from `agreement_py.py --out`). Record the whole runnable form.
Trap: do not run detectors inside `check`; its contract is under a second in a bare python.
**E13-RULE-LINK** (unbuilt). CLAUDE.md and AGENTS.md get no class; comment-readback.md and writing-for-agents.md get one each. Open choice (R): the ledger's own reasons say no class holds an instance of either (a post that exits 0 with another body than the file sent; a record sentence without a measurement, a second handover), and that I5 is not it. The planner names the two classes; without that the builder leaves this card and builds the rest. Trap 1: `rule_records` refuses a rule both linked and given a reason in `_unlinked_rules`: the reason leaves with the link.
Trap 2: `_self_test_yield` compares whole `RULE ...` lines, so the per-round counts go on a line with another prefix. Control: the 8 linked rules keep their lifetime counts.
**D14-s2-75** (open). M: `p2_fact_twice.py --control` ends in `AssertionError: thermal_model.py: 'if two_zone_mode == const.TWO_ZONE_MODE_ON:' found 0 times`, exit 1. M: three of the five anchors are found 0 times: this one (now in entry_config.py), D2-s1-01 (now cop_law.py, `maximum(CARNOT_RATIO_FLOOR, ...)`)
and D2-s1-02 (the floor is gone); D12-s3-01 and D2-s3-06 are found once. Nothing on the gate runs `--control`, so they died unseen. Recommended: drop the three rows and let `--fixture`, which the class ratchet does run, refuse an anchor not found exactly once.
Moving the rows instead reads MISSED: f04 and f15 name thermal_model.py themselves, the JUDGED rows name the old files, and F04's PERTURB anchor is the same dead text.
Trap: measures-honest refuses a count BELOW its record too, so a moved P2 count is set in class_ratchet.json in the same commit; number-door records 31 and measures-honest 32 on that one line (33 at main).
**D1-s1-74** (open). M: `d1-solve-state` prints 4 lines for 2 functions, `_hybrid_replayed` and `_sysid_step_off_loop`. enumerate.py:85 knows `_await_off_loop` and `_await_optimize`, not `_await_process`; `d1solve` (:386-423) keeps only functions that hand `self._...` across.
Recommended: add `_await_process` and print every function that hands work to a dispatcher, with `copies its inputs` where no attribute crosses. Missed today: _async_update_data, _held_solve, _learning_ports, _pipeline, _with_sensor_advisor,
async_diagnose_interval, async_simulate, estimate. Failing arm (W): a planted function that awaits `_await_process(job)` is one line. D1.md step 4 cites the universe and stays true.

## Part B (M: 73 sites = 10 writes + 63 holds; 1022 cells = 73 x 14)
**D16-s1-05** (open). M: importing the harness loads 28 package modules, among them `inputs` and `log_latch` of HOLD_MODULES. R: that import (product_reads.py:173) runs before the import hook goes in (:299), and the hook patches a module only as it executes, so neither is ever patched.
Fix, owner `launch()`: move the block from `import harness` to `harness.Results.check, harness.FakeServices.async_call, harness.FakeEntry.__init__ = check, call, entry` below `sys.meta_path.insert(0, _Hook(patches))`. No patch function uses the harness (R). M: with the block moved, the existing self-test passes (634 arms, exit 0, 106 s on a loaded machine); the line for `held()` and the new arms below have not been run.
Trap: a module that binds `log_held` from a patched log_latch is then wrapped twice and the inner wrapper records a second hold at the recorder's own line. First line of `held()`:
`if sys._getframe(1).f_code is sys._getframe(0).f_code: return real(*a, **kw)`
Failing test (W), in `self_test()` of product_reads.py; today the new row reads `not witnessed: site never reached before the check`:
```python
# FAKE_HARNESS, before `class Results:`, as the real harness does
import sys
sys.path.insert(0, "custom_components")
from heatpump_optimizer import inputs
# FAKE_ARBITER: line 2 and line 6 only; the write lines must stay at :8, :10, :12 and :14
from . import inputs, off_restore
        log_held("held") if coord.hold is True else off_restore.arm() if coord.hold == "restore" else inputs.stale() if coord.hold == "inputs" else coord.held()
# plant()
    w(f"{PKG}/inputs.py", "from .log_latch import log_held\ndef stale():\n    return log_held('stale')\n")
# FAKE_SCRIPT, before `r.check("always-fails", False)`
stale = coord(hold="inputs"); asyncio.run(pump_arbiter.apply(stale, T0))
r.check("inputs-held", True)
# self_test(): the row goes LAST in `ops`, the arms name rows by index
            HI = next(c.split(" |")[0] for c in cells if c.startswith(f"hold {PKG}/inputs.py"))
            #   (f"{HI} | idle", "inputs-held")
            arm("a hold in a module the harness loads before the script is reached", v(24), "reached")
            arm("no hold is recorded at the recorder's own line", [h["site"] for h in base["holds"] if PKG not in str(h["site"])], [])
            # and the RESULT arm becomes examined=9 moved=8 reached=4
```
**D16-s2-03** (open). R: a pass opens only round `pump_arbiter.apply` (`patch_arbiter`, :230-256); supply, frequency, valve and circulation writes fall outside (finder: 524 of 754). write-door corrects the SITE of such a write (the recorder walks out of write_door.py), not its missing pass.
Entries outside it on hold-ledger (R): coordinator `_command_frequency`, `_write_supply`; pump_arbiter `switch_supply` and `supply_tick`, which runs as its own task; early_cutoff.py:382; circulation `command` and `async_drive_space`; heat_curve `write_displace`, `write_persistent`; pump_mode.py:382.
Recommended, rather than a pass round each: when no pass is open, `call()` and `held()` append one from the newest coordinator built on that `hass` (`patch_coordinator` already sees every one built), by the same `plan_state` and `ordinal`. A write on a `hass` with no coordinator stays `outside every pass`, as the present arm wants. Failing arm (W): FAKE_COORDINATOR gets, at its end, a method that writes `number.set_value` outside `apply`;
its `| idle` cell reads `not witnessed: state differs (recorded outside every pass)` today and `moved` after.
**D16-s1-04** (open). R: `token_holds` (:117-140) answers None for boost-partial, disinfection and upgrade, and for unavailable on a hold: 3 x 73 + 63 = 282 of 1022 cells no run can witness. STATES is read from D16.md's table, so dropping a state changes the brief: record it instead.
Fix, in the pass record: a live space boost, the disinfection cycle held on, the store's origin, and the entities that read unavailable when the pass opened (a hold then has its answer). Failing arm (W): for every state of `census.STATES` one recordable pass makes `token_holds` True.
**D16-s1-78** (open). M: `write assistant_flow.py:141 async_answer_from_ai_task domain=?` and `write coordinator.py:2488 _disinfection_switch domain=?` are printed. The first is a read whose domain is a constant's name (READ_ONLY_DOMAINS, enumerate.py:73, holds only `weather`, and only literals are read);
the second is a reference handed on, while the call itself in disinfection.py prints as an unlisted writer. write-door's `domain_node` and `sender` are the one place for both: resolve a module constant there. help-page and assistant-removal delete assistant_flow.py (R), so the first line goes with them and only the second is left to build.

## Part C (M: 240 levels, 6 surfaces)
**D12-s2-05** (open). M: operation_mode 5, energy unit 3, flow unit 8, power unit 4, temperature unit 7, language 6, tank_volume 3, house_size 3, ha_version_floor 1, ha_version_typed 1 = 41 levels; OPTION_KEYS (:50-57) has none of these axes, so each answers `no witness: no observable in the stub`.
Fix: tank_volume by CONF_DHW_TANK_VOLUME, house_size by CONF_HEATED_AREA with CONF_HOUSE_HEAT_LOSS_COEFFICIENT. Trap 1: these levels print as the words min, default, max; their numbers stand in objective.json's axis. Trap 2: `entry()` records a non-string as None: record numbers.
Trap 3: operation_mode has no CONF_ constant (M), it is the running mode, not an option. Language and units need their own observable (the config's language, a state's unit). One run has one Home Assistant version: both version axes leave this ledger's universe with that reason.
Failing arm (W), on the real tree: every axis has an observable or a row in a table of reasons, and an axis in neither is refused by name.
**D12-s3-76** (open). R: `switch_of` hands the bare string UNHELD_ENTITY to the list-valued CONF_PV_FORECAST_ENTITIES, and production's `_entities` reads a non-list as (). `entry()` counts an empty list as present, production as absent.
Fix: `observables` answers `("list", key)` for a slot the form takes several of, `switch_of` writes `[UNHELD_ENTITY]`, `entry()` leaves out an empty list. Failing arm (W):
`arm("a list slot is switched as a list", switch_of(("list", "pv_forecast_entities"), ["absent", "present"], "absent", 0)["to"], [UNHELD_ENTITY])`
**D12-s1-73** (open). M: CONF_COMPRESSOR_FREQ_SENSOR, CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES and CONF_ROOM_TEMPERATURE_ENTITIES have 0 level lines. R: the pattern `CONF_[A-Z0-9_]+_ENTITY` misses them; settings-table moves the axis' file and keeps the pattern.
Fix: `flow_slots()` of enumerate.py is the owner of what the form offers; the population must contain it. Failing arm (W), on the real tree: every key of `flow_slots(REPO)` is a printed axis.
Trap 1: widening the pattern to `_ENTITIES` prints CONF_PV_FORECAST_ENTITIES twice while its own axis stands. Trap 2: tests/card.mjs `rowOf` sends `_ENTITY` and `_ENTITIES` to `other_entity`; CONF_COMPRESSOR_FREQ_SENSOR matches neither and reddens "all axes map to a DESIGN row" until it is named there.

## Part D
**D14-s3-01** (open). M: `check` prints `336 in-tree judge survivors (rounds [8, 10, 11])` and `0 violation(s)` while VERSION is 12.0.0: round 12 is closed, has no record and reads as clean. R: `survivors()` globs round*/JUDGE.json; `check` reads neither VERSION nor class_ratchet.json.
Fix: `check` refuses a round from the first in the tree to the closed one that has neither a judge record nor a recorded reason; a trial version (13.0.0b1) closes nothing. Failing arm (W): a planted tree with VERSION 12.0.0 and round11/JUDGE.json alone prints `CLOSED-UNRECORDED: round 12`; with VERSION 12.0.0b1 it prints none.
Trap: it reddens main unless the record or the reason for rounds 9 and 12 lands first; the self-test's planted trees need a VERSION.
**E13-D12-LEDGER, E13-D16-LEDGER** (unbuilt). M, rows per seat: D12 199, 198, 152; D16 132, 67, 123. Every row cites a script under dev/audit/rounds/round13/<dimension>/<seat>/ but two of D16-s1's, which cite tests/. Merge into dev/audit/rounds/round13/product-reads/generality.tsv and operation.tsv.
Trap: D16 rows are keyed `file:line` at 9b111749ab, and the reader refuses a row that names no current cell (exit 2): convert with `operation_runner.py migrate --legacy TSV`. They close when the reader prints more than 3 and more than 4.

## Part E
**Severity fields** (unbuilt). `effect`: harm, large, noticeable, none, process. `reach`: wide, some, rare, n/a. `effect_size`: text, the measured size with its unit, or `size not measured`. All three join `required` from round 14; older reports stay valid under their own round.
Places: finding.schema.json, FINDING_REPORT in audit-find.js (`fold_ledger.py sync` writes its block; agreement.mjs refuses drift), votes and verdicts in audit-verify.js. Control: round 13's judged findings get the levels of RERATED.tsv in the plan's sources.
**Uncrossed levels** (unbuilt). R: on severity-text they stand as `Level, uncrossed:` or `Levels, uncrossed:` in D1 step 2, D2 step 5, D4 step 1, D12 step 1 and D16 steps 3 and 4: one universe can read them from the briefs.
Trap 1: the comma separates two levels in D16 and joins one in D4 ("a limit a sentence names, in a house that raises it"): write `;` between levels, or the count is wrong by one. Trap 2: that branch paid for each such sentence with a cut in the same file, so a command's name there needs a cut too.
Control: one level removed moves the count by one.
