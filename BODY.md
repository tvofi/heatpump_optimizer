Survivor routing for the mutation ledger (R11-MUTATION-SURVIVOR-ROUTING; approved design `design/r11-mutation-survivor-routing` 70340a1e, revision 2, verdict 8084d566). Owner ruling 2026-12-05: the target is every site classified; an accepted gap is time-boxed debt with an owner and a date. Before this PR no register row in `tests/mutation_survivors.json` and no `gap` row under `tests/mutation_ledger/survivor_triage/` named an owner, and nothing read one back.

What lands, all in the owning seam `tests/mutation_table.py`:

- **Grammar** (`OWNER_GROUP`, `OWNER_ISSUE`, `OWNER_DEBT`, `owner_problem`). `owner` is a roster group's bare ID (`R[0-9]+-[A-Za-z0-9-]+`), `issue:<N>` with N > 0, or `debt:D3-s<k>`. A `debt:` owner is valid only when D3 seat `s<k>` of `dev/audit/config/scopes.json` covers the row's module. `debt_seat_covers` answers that with `check_scopes.py`'s own `resolver`, `rest` included, loaded once. A gap row also carries `due` and a register row carries `since`, both strict `YYYY-MM-DD` (`_iso_day`). Its two dash positions refuse the basic (`20261209`) and week (`2026-W50-1`) forms that `date.fromisoformat` alone accepts. It checks dash positions rather than a second copy of the date pattern, because the agreement lane flags a duplicate pattern literal.
- **Check** (`routing_problems`, beside `triage_problems`):
  - Every lane, wired into `main()` right after `triage_problems`:
    - a gap row with no owner, a bad owner, or a missing or malformed `due`;
    - `owner`, `due` or `since` on an equivalent row;
    - a malformed `owner` or `since` on a register row.
  - On a reference date (Nightly and `--routing` only):
    - an unowned register row more than `ROUTING_AGE_DAYS` = 3 days past `since`;
    - an unowned register row with no `since`, or a `since` after the date, because its age is unknowable (fixer.md step 16);
    - a gap row past its `due`.
  - Against the live list:
    - a group owner that no live group holds;
    - the empty list itself.
- **Writer.** `record_survivors(pins, run, since, unpinned)` keeps a retained row whole, `owner` and `since` included. A new row gets `since` (the run date, `RUN_DAY`) and no owner. A row retired by a pin, a triage or an edit leaves with its owner.
- **Nightly.** `mutation-ledger-push` gets a new step, "Grade the survivor routing on main", after "Report whether the slice reached main". It resets to a fresh `origin/main` and calls `nightly_routing(<run date>)` in the same `python3 -I -c 'import mutation_table as m; …'` form as the job's other steps. The job's existing check "mutation-ledger measures without a write grant and mutation-ledger-push writes only rows" refuses any `mutation_table.py --` invocation there. `nightly_routing` first calls `live_groups`, which resolves the round as the highest `refs/heads/handoff/audit-r<N>-roster` from `git ls-remote` (verdict note 2), fetches that ref, and keeps its newest roster's `carry_receivable` groups. It then calls `routing_report` on the run date. An unreadable ref and an empty live list each exit red with their cause.
- **Board read.** `python3 tests/mutation_table.py --routing [--today D] [--live-groups F]` prints the summary line, one `UNROUTED … -> <suggested owner>` or `EXPIRED …` line per row, then every refusal. `tools/audit/enumerate.py d3-sites` gains the state `debt:D3-s<k>`: an accepted gap or a recorded survivor routed to that seat. `--state debt` selects all seats, `--state debt:D3-s2` selects one, and `--by-file` now prints four counts.
- **Routing (deliverable 4).** I chose an owner for each of the 130 register rows and 66 gap rows at the merge base f119b826 (128 register rows after the merge of 0f8d28a7; `## Head`):
  - The register anchors that a live MUTPIN brief names for this field go to that group: `drift.py:Cusum.update CMP_BOUND 6f85c405` to R11-MUTPIN-drift and `name_match.py:score_name GUARD_OFF 9f3c78a6` to R11-MUTPIN-name-match; the latter was killed on main (#4129) and left the register at the merge of 0f8d28a7. The two other such anchors, `frontend.py:_www_dir RETURN_DEL d3737df2` and `pump_arbiter.py:hold CMP_BOUND 7549b59b`, were killed on main (201727cd, 3ba5aa31) and have left the register.
  - Every other row goes to the D3 seat covering its module. No other live group owes test debt for these sites. The live groups whose `files` name these modules are production fixes. R11-D3-PINS-solver-p3 owns judged finding ids, not these anchors.
  - The issues that gap-row reasons cite (2819, 1736, 2261, 2229, 1217, 1425, 1410, 1437, 1524, 1718, 363, 1396, 2282) all read state `closed` (`gh api repos/tvofi/heatpump_optimizer/issues/<N> --jq .state`). Every group a gap row's reason cites is closed or absent from the live roster (R9-*, R10-*, R11-OUTSIDE-HONEST-STARTS-RUNS[-P2], R11-SEAM-wallclock-dst). So no gap row is routed to an issue or a group.
  - **How each `due` was chosen (verdict note 3).** All 66 gap rows are `debt:D3-*`, so each gets `2027-01-11`, the expected close of round 12, whose D3 finder receives the debt. That date is the round-11 closure (2026-12-11, stated in the MUTPIN briefs) plus one round length. The round length is 31 days, measured as the first `dev/audit/rounds/round10` commit (2026-10-15) to the first `round11` commit (2026-11-15), each from `git log --reverse --format=%cs -- dev/audit/rounds/round1N | head -1`.
  - The `--routing` suggestion was the proposal, and I wrote the decisions above. No `verdict`, `reason` or `old` changes, and no site moves between the register and a verdict (control in `## Null control`).

Departure from the design, forced by the ledger's canonical form (fixer.md step 17, raised here): `layout_problems` refuses a row whose bytes are not `row_text`, which sorts keys. So `owner` and `due` sit in sorted position (`due` after `anchor`, `owner` after `old`), not after `verdict`. The effect is that the §5 reviewer control prints nothing at all, rather than the one comma the design predicted. The forward-carry text says "sorted position" for the same reason.

D12: nothing under `custom_components/**` or `www/**` changes, so no combination matrix is owed and no golden moves. No D12 gap was found outside scope.

## Head

`53da8adfc3589cca086616c211acec303c963d13` merges origin/main `2ebc53eb34cc58fa336d21eba1bacce5fcd34176` (its second parent) into the previous head `c0e5aa428a873a5c3afc43f7987239bd734c16db`. It is a conflict repair (GitHub read the PR `DIRTY`), so failing-test-first does not apply. `git merge --no-edit origin/main`, with the claimnotes and ledgermerge drivers configured, merged `tests/closures.json` (ledger driver), `tests/entities.py` and `tests/mutation_table.py` automatically. It left one conflict.

Hand-resolved, the only hunk the delta reviewer needs to read (`git diff c0e5aa428a 53da8adfc3 -- tests/mutation_survivors.json`):
- **`tests/mutation_survivors.json`** (content conflict). Main's R11-MUTPIN-coordinator merges (a1817cef30, 675f4f3de7, through 40eb3de48c) deleted 21 `coordinator.py` register rows. This branch had only added `owner` to each of them. Main's deletion is kept, and every other row stays as this branch wrote it, `owner` included: 238 rows before, 217 after. No other key differs from main's file. Main's rule (`record_survivors` keeps a row only while its anchor is unpinned on the same text) accounts for all 21: 12 have a `killed_by/coordinator.py/<stem>.json` record at the head, 8 have a `survivor_triage/coordinator.py/<stem>.json` record added on main, and 1 (`_contract_comparison CMP_BOUND 8635e542`) names a line that main edited, so its `old` text is no longer in `coordinator.py` at origin/main.

Checks at `53da8adf`: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`, rc 0. `python3 tests/mutation_table.py --routing` printed `MUTATION ROUTING @2026-12-10: 217 open, 217 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0. `vacuous_probe.py` printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. `python3 tests/closure.py select` printed `MODE: FULL`, so CI runs the full suite. No budget, golden, claim file, VERSION or manifest moved. Nothing under `custom_components/**` or `www/**` changed, so no D12 matrix is owed. This merge is authored `hpo-fixer`, the identity the setup line pins.

`c0e5aa428a873a5c3afc43f7987239bd734c16db` merges main `6ece58f` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`88e8d1c68d9c5a8356f05e98c8becc7960b81d5e` merges the authored code head `650362e09293e80c797b7c1b44af54bb1bca3495` and then merges origin/main `44bcd60824` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`650362e09293e80c797b7c1b44af54bb1bca3495` is this PR's head, measured 2026-12-09T23:35Z against origin/main `2c2d7a2dc317927abbe5e605516b101bfb0b6943` (its second parent). It is one merge commit over the previous head `ad003b0118c7f24f9c2450c41a50cd4a6d398879`, dispatched as a conflict repair (the bus review packet's structure refusal), so failing-test-first does not apply; the delta reviewer reviews from `76746dc12f2a1d9b114e79d6491fced9455dad2e`. `git merge --no-ff origin/main` (claimnotes and ledgermerge drivers configured) reported two conflicts; the ledger driver resolved `tests/closures.json`.

Resolution, per file (rule: a mutant main kills keeps main's record; never both a `survivor_triage` and a `killed_by` record for one mutant id):
- **`tests/mutation_ledger/survivor_triage/sensor.py/_gap_energy_rate.CMP_BOUND.6c88eaac.json`** (modify/delete). Main's R11-MUTPIN-sensor (72692578bd) deleted it and added `killed_by/sensor.py/_gap_energy_rate.CMP_BOUND.6c88eaac.json` (`killed_by: tests/features_surface.py`); this branch had only added `owner`/`due`. Main's deletion kept.
- **`tests/mutation_survivors.json`** (content conflict, one hunk). Main deleted 18 `sensor.py` register rows; this branch had only added `owner` to each. Each of the 18 has a `killed_by/sensor.py/<symbol>.<op>.<hash>.json` record at the head (a per-anchor directory check, 18 of 18 `['killed_by']`, 0 `survivor_triage`). Main's deletion kept. `git diff origin/main 650362e092 -- tests/mutation_survivors.json` has no `-` line; its 238 `+` lines are this branch's `owner` keys.
- Null control for the one-record rule: the stems present under both `survivor_triage/` and `killed_by/` at the head are three (`config_flow.py ..._entities_errors.RETURN_DEL.421708f2`, `dhw_planner.py ..._build_dhw_requirements.GUARD_OFF.d5301036`, `sysid.py ...step.RETURN_DEL.440ee7e3`), each already on origin/main with a different `~N` occurrence suffix (distinct sites sharing a hash), none from this merge.

Checks at `650362e092`: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `python3 tests/mutation_table.py --routing` printed `MUTATION ROUTING @2026-12-09: 238 open, 238 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`. `comment_ratchet.gate('origin/main')` printed `ok` for both arms (long_units_base=2271, long_units_head=2271), `tests/features_plan.py` included. `vacuous_probe.py` printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.


Earlier red repair fire, 2026-12-09T22:49Z: the code head was unchanged at `ad003b0118c7f24f9c2450c41a50cd4a6d398879`, re-measured against origin/main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`. `git merge-tree --write-tree origin/main ad003b01` exits 0 with no conflict. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `comment_ratchet.gate('origin/main')` at the head printed `ok` for both arms (long_units_base=2271, long_units_head=2271). `vacuous_probe.py` printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

`ad003b0118c7f24f9c2450c41a50cd4a6d398879` merged the authored code head `9bcac193db8af9dff5833f3f3c335e0133645ffb`.

`9bcac193db8af9dff5833f3f3c335e0133645ffb` was this PR's code head, measured 2026-12-09T21:02Z against origin/main `037b184326` (its second parent and the merge base). It is one merge commit over the previous PR head `76746dc12f2a1d9b114e79d6491fced9455dad2e`, dispatched as a conflict repair (`DIRTY`), so failing-test-first does not apply. `git merge-tree --write-tree origin/main 76746dc1` reported two conflicts; `tests/closures.json` was merged by the ledger driver and `tests/entities.py` auto-merged.

Resolution, per file:
- **`tests/mutation_survivors.json`** (content conflict, two hunks). Six rows present at the merge base were deleted by main's mutpin merges (#4146 `topology.py` x5: `_slot_lines`, `_window_peak`, `outdoor_cop_miss_sek`, `render_text_summary`, `suggest_house_power_entity`; #4162 `manual_plan.py:parse_channel GUARD_OFF 1375fd1e`); this branch had only added an `owner` to each. Main's deletion kept: re-adding them would list a killed mutant as a survivor. Every other row is the auto-merge of both sides. Rule: `git show <merge-base>:tests/mutation_survivors.json | grep -c '<anchor>'` reads 1 and `git show origin/main:...` reads 0 for each of the six.
- **`tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json`** (modify/delete). Deleted on main by #4162, which kills the mutant; this branch had only added `owner`/`due`. Main's deletion kept.

Re-run at this head: `python3 tests/mutation_table.py --routing` prints `MUTATION ROUTING @2026-12-09: 256 open, 256 routed, 0 unrouted (0 past 3 d), 67 gap, 0 gap unowned, 0 gap past due`, rc 0 (the null control is the previous head's own reading below, 47 unrouted before its routing commit); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`; `python3 tests/doc_claims.py` prints `ALL 462 checks PASSED`, including the 40-word comment ratchet; `vacuous_probe.py --head HEAD --base 037b184326` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; `python3 tests/closure.py select` prints `MODE: FULL` (`.github/workflows/nightly.yml changes the gate itself`), so CI runs the full suite. No budget, golden, claim file, VERSION or manifest moves; nothing under `custom_components/**` or `www/**` changes, so no D12 matrix is owed.

For re-review, the delta from `76746dc1` is `git diff 76746dc1 9bcac193 -- tests/mutation_survivors.json tests/mutation_ledger/survivor_triage/`; the rest of the merge is main's.

The previous head's section follows, unchanged.

`76746dc12f2a1d9b114e79d6491fced9455dad2e` merges the authored code head `1d4875c50a8ba18b8caf3f0f33d33c4b4421ea98` and then merges origin/main `11409a606b` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1d4875c50a8ba18b8caf3f0f33d33c4b4421ea98` is this PR's code head, measured 2026-12-09T08:02Z against origin/main `11409a606b` (its second parent through `1d4875c50a^`, and the merge base). It is two commits over the previous PR head `fdf34dff492534b5a9c1cc5270290e43bcf1a36e`, dispatched as a conflict repair, so failing-test-first does not apply:

- `fcb2c22169` merges origin/main `11409a606b`. `git merge-tree --write-tree origin/main fdf34dff` reported a content conflict in `tests/mutation_survivors.json` only. Resolution: a three-way, key-wise merge over the stage-1/2/3 blobs, written in canonical form (`json.dumps(indent=2, sort_keys=True)`, which reproduces main's blob byte for byte). 16 rows (4 `snapshots.py`, 9 `sysid.py`, 3 `thermal_model.py`) had only gained an `owner` on this branch and were deleted by main (`ci: record nightly kills`), so main's deletion wins: re-adding them would list a killed mutant as a survivor. Main's 47 new rows are kept. No key was changed by both sides in any other way.
- `1d4875c50a` routes main's 47 new rows, each to the owner `python3 tests/mutation_table.py --routing` proposes (`UNROUTED <anchor> since None -> <owner>`), the rule 169727c00e and 59ed6b0ede used. Null control: at `fcb2c22169` the board read exits 1 with `MUTATION ROUTING @2026-12-09: 262 open, 215 routed, 47 unrouted (47 past 3 d), 68 gap, 0 gap unowned, 0 gap past due`; at this head it prints `262 open, 262 routed, 0 unrouted (0 past 3 d), 68 gap, 0 gap unowned, 0 gap past due`, rc 0.

Re-run at this head: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `vacuous_probe.py --head HEAD --base 11409a606b` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`; `python3 tests/closure.py select --diff 11409a606b` prints `MODE: FULL` (`.github/workflows/nightly.yml changes the gate itself`), so CI runs the full suite. The reviewer's driver (verdict/4130 b6a695b8 `evidence/driver.py`, which execs `tests/entities.py`'s survivor-record and routing checks) prints `DRIVER: 0 red`. No budget, golden, claim file, VERSION or manifest moves; nothing under `custom_components/**` or `www/**` changes, so no D12 matrix is owed.

For re-review, the delta is `git diff fdf34dff 1d4875c50a -- tests/mutation_survivors.json`; the rest of the merge is main's.

The previous head's section follows, unchanged.

`fdf34dff492534b5a9c1cc5270290e43bcf1a36e` merges the authored code head `1010bbc7cc57795f3c7570dc203434aaeafffac4` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1010bbc7cc57795f3c7570dc203434aaeafffac4` is this PR's code head. It was measured on 2026-12-09 (UTC) against origin/main `2d1d24a48c`, which is its second parent and the merge base. It is one merge commit over the previous PR head `4f95d4d019e2a2b1150c5ef1ff3504c447784b4b`. It was dispatched as a conflict repair, so failing-test-first does not apply. `git merge-tree --write-tree --name-only origin/main 4f95d4d0` reported a content conflict in two files. The ledger driver merged `tests/closures.json` (`closures.tests/entities.py` as a set, 636 entries), and `tests/entities.py` auto-merged.

- **`tests/mutation_survivors.json`.** This branch had added an `owner` to every register row. Main's `ci: record nightly kills` added 73 rows with no owner and deleted 5 that it records as killed.
  - Resolution: a three-way, key-wise merge over the stage-1/2/3 blobs, written in canonical form (`json.dumps(indent=2, sort_keys=True)`). The 5 deleted rows had only gained an `owner` on this branch, and each has its `tests/mutation_ledger/killed_by/` file on main, so main's deletion wins. Re-adding them would list a killed mutant as a survivor. The 5 rows are `drift.py:Cusum.update CMP_BOUND 6f85c405` (it was `R11-MUTPIN-drift`), `optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory GUARD_OFF 2641a2a6`, `optimizer.py:HeatPumpOptimizer._optimize_with_dhw CMP_BOUND ac159d7b`, `optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 5fc3725f` and `sysid.py:SystemIdentification._size_step_power CLAMP_DROP 1d68a67f`.
  - Main's 73 new rows are then routed as 169727c00e and 59ed6b0ede routed the earlier batches. Each gets `mutation_table.suggest_owner(anchor, None)`, the D3 seat covering its module: `debt:D3-s1` 34, `debt:D3-s2` 12, `debt:D3-s3` 27. The `None` keeps the established rule. With the live roster, the call proposes a live roster group for 52 of the 73; a live group's bare ID goes stale when that group closes.
  - Read-back, by `json.load` against each parent: 231 rows, against main's 231 and the previous head's 163. Every main row is present, equal to main's in every field but `owner`. Every previous-head row is present with every field equal, except the 5 deleted. No row is in neither side.
  - Line control: `git diff origin/main HEAD -- tests/mutation_survivors.json` removes 0 lines. `git diff 4f95d4d0 HEAD` removes only the 5 killed rows.
- **`tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json`.** Main moved `ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json` to this name when the two-zone batch left `simulate_trajectory_batch` (e88ca1b5d7), and changed only `anchor` and `old`. This branch had added `owner` `debt:D3-s1` and `due` `2027-01-11` to the old file.
  - Resolution: main's file, with this branch's `owner` and `due`. Line control: `git diff origin/main HEAD -- <file>` adds only those two lines. `git diff -M 4f95d4d0 HEAD` changes only main's `anchor` and `old` lines.
- **Main's two new gap triages.** These are `_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json` and `_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json`. Each was recorded with no `owner` or `due`, which this branch's offline `routing_problems` refuses on every lane. Before routing, `python3 tests/mutation_table.py` printed `MUTATION TABLE REFUSED -- … unrouted` with 4 lines, `no owner` and `due None` for each. Each now gets `debt:D3-s1` (`suggest_owner`, as its sibling 673651e9 has) and `due` `2027-01-11`, the date every one of the 66 earlier gap rows carries, by the rule in the routing paragraph above.

Re-run at this head (`PYTHONPATH=tests/hastub`):

- `python3 tests/mutation_table.py --routing --today 2026-12-09` prints `MUTATION ROUTING @2026-12-09: 231 open, 231 routed, 0 unrouted (0 past 3 d), 68 gap, 0 gap unowned, 0 gap past due`. Null control: at the merge before routing, it exited 1 with `231 open, 158 routed, 73 unrouted (73 past 3 d), 68 gap, 2 gap unowned`.
- `python3 tests/mutation_table.py` prints `MUTATION TABLE PASSED (empty scope)`, rc 0.
- `python3 tests/entities.py` prints `ALL 2931 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/enumerate.py --self-test` prints `SELF-TEST passed (167 arms)`.

Main's versions of the same scripts were run in a worktree of origin/main `2d1d24a48c` that holds this head's `tests/mutation_survivors.json` and `tests/mutation_ledger/`. Main's `tests/mutation_table.py` prints `MUTATION TABLE PASSED (empty scope)`, rc 0, and main's `tests/entities.py` prints `ALL 2926 ENTITY CHECKS PASSED`, rc 0. So main's scripts accept the routed ledger.

Scope: `python3 tests/closure.py select --diff 2d1d24a48c` prints `MODE: FULL -- every test script runs, nothing is scoped out.` (`.github/workflows/nightly.yml changes the gate itself`), so CI runs the full suite. `vacuous_probe.py --head HEAD --base 2d1d24a48c` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. No budget, golden, claim file, VERSION or manifest moves. Nothing under `custom_components/**` or `www/**` changes, so no D12 matrix is owed.

For re-review, the delta is `git diff 4f95d4d0 1010bbc7cc -- tests/mutation_survivors.json tests/mutation_ledger/survivor_triage`. The rest of the merge is main's.

The previous head's section follows, unchanged.

`4f95d4d019e2a2b1150c5ef1ff3504c447784b4b` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`4f95d4d019e2a2b1150c5ef1ff3504c447784b4b` merges the authored code head `169727c00ec05115402a5d2e9882ea154715b061` and then merges origin/main `bd8cfa6d12` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`169727c00ec05115402a5d2e9882ea154715b061` is this PR's code head, measured 2026-12-07 against origin/main 356e7dca8c (an ancestor of this head). origin/main has since moved to bd8cfa6d12, the v10.2.3 stamp; `git merge-tree --write-tree --name-only bd8cfa6d12 169727c00e` reports no conflict (tree 49f1c01bf7), so it is not merged in (`fixer.md` step 6). It is two commits over the previous handoff head `3feac574e54277fd32b2a380efcc122494fe7741`, which `git merge-tree --write-tree origin/main 3feac574e5` reported conflicting in `tests/mutation_survivors.json` (`closures.json` merged by its ledger driver, `closures.tests/entities.py` as a set of 635):

- 2c3b655f71 merges origin/main 356e7dca. Resolution by a three-way, key-wise union over the stage-1/2/3 blobs: every row from either side kept, fields combined. Main's `ci: record nightly kills` (f4f215ea0a) added 37 rows and deleted two that `tests/mutation_ledger/killed_by/` now holds: `diagnosis.py:diagnose_record GUARD_OFF 6f3e5c55` and `name_match.py:_device_words CLAMP_DROP 4979b537`. This branch had only added an `owner` to those two. The resolution takes main's deletion, because re-adding them would list a killed mutant as a survivor. Read back with `json.load` against each parent: 163 rows. Every row of main's 163 is present with every field equal. Every row of the previous head's 128 is present with every field equal, except the two deleted rows. No same-field value conflict arose.
- 169727c00e gives an `owner` to the 37 rows main added without one, as 59ed6b0ede did for the earlier batch. Each owner is `mutation_table.suggest_owner(anchor, None)`, the D3 seat that covers its module: `debt:D3-s1` 19, `debt:D3-s2` 4, `debt:D3-s3` 14. Rule check: across the previous head's 128 owners, that same call reproduces 127. The one it misses is `drift.py:Cusum.update CMP_BOUND 6f85c405` -> `R11-MUTPIN-drift`, a live-group owner. Null control: at 2c3b655f71, `python3 tests/mutation_table.py --routing` exits 1 with 37 `unrouted, and with no since` refusals, while at the previous head it printed `128 open, 128 routed, 0 unrouted`. At 169727c00e it prints `MUTATION ROUTING @2026-12-07: 163 open, 163 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0.

Scripts that read `tests/mutation_survivors.json` (`grep -rl mutation_survivors.json tests tools .github`: `tests/mutation_table.py`, `tests/entities.py`, `tests/closure.py`, `nightly.yml`) were run with `PYTHONPATH=tests/hastub`. `tests/mutation_table.py` printed `MUTATION TABLE PASSED (empty scope)`, rc 0, at 169727c00e. `tests/entities.py` at 2c3b655f71 (the merge; 169727c00e only adds `owner` values, and entities.py's own survivor checks read the committed file only for its existence, with the rest on temporary ledgers) printed `1 of 2903 ENTITY CHECKS FAILED`, rc 1. The one red is "a measured script's late-writing descendant is waited for, not recorded as nodata": in its planted `wait_s=0` arm the stub coverage stage did not print `left descendants still running`. That check came from main (ba8593ecfe) and was already at 3feac574e5, where this script printed `ALL 2903 ENTITY CHECKS PASSED`. The merge changes no file of the coverage stage it drives (`git diff --stat 3feac574e5 169727c00e -- tests/run.sh tests/coverage_ratchet.py tools/ci`: `tools/ci/selftest_closures.json`, 1 line). It ran while a second `derive_closures.sh --single tests/entities.py` was loading this host. This is read as a timing red unrelated to this delta, and CI's run of `tests/entities.py` is the authority. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at 169727c00e. Scope: `python3 tests/closure.py select --diff 3feac574e5` prints `MODE: FULL` (`tests/case_select.py changes the gate itself`, from main), so CI runs the full suite. Prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, as briefed. No budget changes. The delta for re-review is `git diff 3feac574e5 169727c00e -- tests/mutation_survivors.json`; the rest of that diff is main's.

The previous head's section follows, unchanged.

`3feac574e54277fd32b2a380efcc122494fe7741` is this PR's head, measured 2026-12-07T05:38Z against origin/main 0f8d28a7c2 (the merge base). It is two merge commits over the previous head `536c3d1b031abfcdd0cdb83aa4cb760d0eef7c7f`, which `git merge-tree --write-tree origin/main 536c3d1b03` reported conflicting in `tests/mutation_survivors.json`:

- 6b5abb13a3 merges origin/main 0f8d28a7. Main deleted two register rows, each killed under `tests/mutation_ledger/killed_by/`: `battery.py:VirtualBattery.hours_of_autonomy GUARD_OFF e40d56fc` (#4133) and `name_match.py:score_name GUARD_OFF 9f3c78a6` (#4129). This branch had only added an `owner` to them. The resolution takes main's deletion; re-adding a killed row would list a killed mutant as a survivor. Read back with `json.load`: 128 rows, no duplicate key (`object_pairs_hook` key count equals set size), every one of main's 128 rows present, no row in neither side, and each row equal to main's apart from `owner` and the `owner` equal to the previous head's. The two rows above are the only previous-head rows absent; their null control is the stage-2 file, which holds them.
- 3feac574e5 merges 84837b5bff, the head an earlier dispatch of this topic pushed to `handoff/r11-mutation-survivor-routing-4130-conflict`. Both its parents are ancestors of 6b5abb13a3 and `git merge-tree --write-tree 6b5abb13a3 84837b5bff` equals 6b5abb13a3's tree (2e25727317), so it changes no file and keeps that ref fast-forward.

Gate at 3feac574e5: `python3 tests/closure.py select --diff 0f8d28a7c2` prints `MODE: FULL` (`.github/workflows/nightly.yml changes the gate itself`), so CI runs the full suite. The scripts reading `tests/mutation_survivors.json` (`git grep -l mutation_survivors.json -- tests tools .github`: `tests/entities.py`, `tests/mutation_table.py`, `tests/closure.py`, `tests/closures.json`, `nightly.yml`) were run: `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `ALL 2903 ENTITY CHECKS PASSED`, rc 0; `PYTHONPATH=tests/hastub python3 tests/mutation_table.py` printed `MUTATION TABLE PASSED (empty scope)`, rc 0; `--routing` as in `## Figures`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `vacuous_probe.py --head HEAD --base 0f8d28a7c2`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`: rc 0. No budget changes.

Code-owned: this diff touches `.github/workflows/nightly.yml`, `tests/closure.py` and `tests/mutation_table.py`, all `@tvofi` in `.github/CODEOWNERS`, so it merges only on the code owner's approving review at its head (`main-protect-checks`); arranging that approval is the orchestrator's.

Previous head, for the record of the earlier repair: `536c3d1b031abfcdd0cdb83aa4cb760d0eef7c7f`. It is two commits over the PR head `2b5e6275251debe0177140d413fe558453eec59e`, the merge `Merge commit 'f05f18810c' into fix/r11-mutation-survivor-routing` (parents bf7d222ca8, the earlier PR head, and f05f18810c, the repair4 handoff). Merge base then f119b8260f172ada43f46066512adedd7e5537af.

Delta from the PR head 2b5e6275, for re-review of that delta alone (verdict/4130 b6a695b8, `mutation-vacuous`): two commits, `tests/entities.py` only (`git diff --stat 2b5e6275 536c3d1b03`: 70 insertions, 7 deletions). a25ac2e5bf adds the checks. It is an amend of 12abae3199, where the gate and the mutants ran, that changed only the commit date (`git rev-parse 12abae3199^{tree} a25ac2e5bf^{tree}` prints 675841b7df twice). 536c3d1b03 splits one comment. No line of `tests/mutation_table.py`, `nightly.yml` or the ledger changes. It adds check rows that kill the ten survivors the verdict listed:

- In "every accepted gap and survivor row is owned and dated, …": a grammar row with a valid prefix and trailing text for each owner form (`R11-X junk`, `issue:42abc`, `debt:D3-s2x`), each expected refused (`group_anchor_off`, `issue_anchor_off`, `debt_anchor_off`); `owner_problem(5, …)` expected to be `owner 5 is not a string` (`nonstr_owner_off`); and `routing_problems({<anchor>: "junk"}, {})` expected `[]`, since a non-dict row is `triage_problems`' refusal and routing skips it rather than raising (`triage_nondict_off`).
- In "the nightly routing step's live roster list …": a fetch that fails. The scratch clone deletes its tracking ref and creates `refs/remotes/origin/handoff/audit-r11-roster/blocker`, so the fetch's ref update refuses on a directory/file conflict. `live_groups` must raise `fetching refs/heads/handoff/audit-r11-roster from origin failed: …` (`fetch_fail_off`; under it the message is `no roster readable at …`).
- A new check, "the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date". It points `BUDGETS` and `SURVIVORS` at a temporary ledger and record (restored in `finally`), then runs `main(["--routing", "--today", "2026-12-10", "--live-groups", <file>])`. It asserts rc 1; the summary line `MUTATION ROUTING @2026-12-10: 3 open, 1 routed, 2 unrouted (1 past 3 d), 1 gap, 0 gap unowned, 1 gap past due`; `UNROUTED <climate anchor> since 2026-12-09 -> debt:D3-s2` (a seat proposal); `UNROUTED <pump_arbiter anchor> since 2026-12-01 -> R11-LIVE` (the live group whose files name the module); `EXPIRED <climate anchor> due 2026-12-09 owner debt:D3-s2`; two refusal lines; and `(2, ["--today '2026-13-01' is not a YYYY-MM-DD date"])` for a bad date. This pins `routing_cli_off`, `cli_today_invalid_off`, `report_overdue` and `suggest_live_off`. `main()` line-buffers stdout with `reconfigure()`, so the capture is a `TextIOWrapper` over `BytesIO`, not a `StringIO`.

The three survivors the verdict called equivalent in verdict (`nonstr_owner_off`, `fetch_fail_off`, `triage_nondict_off`) are answered with killing checks on their message, not a survivor_triage or a deletion. Each guard's message names the cause, and that message is what an operator reads on the Nightly or the board.

Gate at this repair. `python3 tests/closure.py select --diff f119b8260f` prints `MODE: FULL` (`.github/workflows/nightly.yml` changes the gate itself). `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f119b8260f ./tests/run.sh` ran at 12abae3199, the first cut of this commit: `MODE: FULL`, 41 ok and 1 FAILED (3178 s, 3 lanes). `tests/entities.py` was ok in 939 s. The one red was `tests/doc_claims.py`'s comment ratchet: `REFUSE tests/entities.py: long units 405 -> 406`, from the new board-read comment, a single sentence over 40 words. `536c3d1b03` splits it into five sentences and changes no other line (`git diff --stat 12abae3199 536c3d1b03`: that comment only, 5 insertions, 4 deletions). An earlier handoff of this topic, at a25ac2e5bf, did not contain the split: the amend that was meant to carry it staged nothing. The scripts whose closure holds `tests/entities.py` were then re-run at `536c3d1b03`: `tests/doc_claims.py` printed `ALL 449 checks PASSED` and `tests/harness_headers.py` printed `ALL 112 HARNESS HEADER CHECKS PASSED`. `tests/entities.py` was not re-run, since its executable lines are byte-identical to the gated cut; the reviewer's driver prints `DRIVER: 0 red`. `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `vacuous_probe.py --head HEAD` printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. That red was local, never on a pull-request check, so `defect-root-cause.md`'s second trigger is not met. Its cheaper detector, `doc_claims.py` alone at 42 s, is the one that caught it.

The repair4 delta this head carries, unchanged:

Delta from the repair3 handoff 59ed6b0ede, for re-review of that delta alone: one merge, `f05f18810c`, of the PR head bf7d222ca8 (itself a merge of origin/main into the PR branch, which repair3 did not contain). `git merge-tree --write-tree --name-only 59ed6b0e bf7d222ca8` reported no conflict; the ledger driver re-merged `closures["tests/entities.py"]` as a set (635 entries). Read back for each side: `git rev-parse 59ed6b0e^{tree} bf7d222ca8^{tree} f05f18810c^{tree}` prints `e38c76a65e` three times, so the merge changes no byte against either side; the PR branch had routed the same four gap rows and 24 register rows to the same owners (56daf6bdf2, d6c041693a). origin/main is f119b826, already an ancestor (`git log HEAD..origin/main` is empty), so no second merge was made. The repair3 delta it carries, unchanged:

- 116ba1fc91 merges origin/main f119b826. `git merge-tree --write-tree --name-only origin/main 89dcd8e8` printed `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`, on two hunks: the rows `frontend.py:_www_dir RETURN_DEL d3737df2` and `pump_arbiter.py:hold CMP_BOUND 7549b59b`, which this branch had routed (`owner`) and main deleted as killed (201727cd, 3ba5aa31). Resolution: both rows dropped, every other row keeps this branch's routing.
- 567129edc5 routes the four gap triages main added without `owner`/`due`: `approach.py:_levels CLAMP_DROP b9e48136`, `runs.py:_mean_excess CLAMP_DROP 2642504f`, `runs.py:_mean_excess CMP_BOUND c3a928c9`, `runs.py:_entry_action GUARD_OFF f0975153`, each `debt:D3-s3`, due 2027-01-11.
- 59ed6b0ede routes 24 register rows that 8a9c9a5e54 (main's `ci: record nightly kills`) added unowned: `debt:D3-s1` 6, `debt:D3-s2` 3, `debt:D3-s3` 15.

Re-run at `f05f18810c`: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py` rc 0; `python3 tests/mutation_table.py --routing --today 2026-12-06` prints `MUTATION ROUTING @2026-12-06: 130 open, 130 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0; `m.nightly_routing("2026-12-06")` prints `LIVE GROUPS: 54` and that line, rc 0. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `vacuous_probe.py --head HEAD`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. Scope: `python3 tests/closure.py select --diff f119b8260f` prints `MODE: FULL` (`.github/workflows/nightly.yml changes the gate itself`). `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f119b8260f ./tests/run.sh` at this head: `MODE: FULL`, `ALL TEST SCRIPTS PASSED`, rc 0 (4217 s, 3 lanes).

Carries: the two items body_push refused at repair3 (7626d9db, 52d2ad7f) are held on the round roster at handoff/audit-r11-roster b18386ca75; `carry_audit.py landed --body BODY.md --topic r11-mutation-survivor-routing-4130-repair4` prints `CARRY-LANDED: 0 missing`, so no op was enqueued.

The production delta, mutation proof and null control below were measured at aef5e4af and are unchanged by this delta: it changes no line of `tests/mutation_table.py`, `tests/entities.py` or `nightly.yml`. The routing figures are re-taken at this head.

## Mutation proof

**At this head, 1d4875c50a: one PROOF per mutant verdict/4130 names.** Spec: the ten named entries of the reviewer's `evidence/spec1.json` + `spec2.json` (each `old` text occurs once in this head's `tests/mutation_table.py`).
`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --spec spec10.json --cmd 'python3 driver.py tests/entities.py'`, rc 0. The driver is the reviewer's, which execs the region of the tree's own `tests/entities.py` from the survived.json writer block to the token-mask block; `tests/entities.py` is named in the argv so rule A reads the tracked script whose checks kill. The whole-file run needs a checkout and ~41 min per mutant (recorded 2482 s); the `## Friction` line on `mutant_run.py --probe` records that cost.

```
PROOF group_anchor_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF nonstr_owner_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF fetch_fail_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF routing_cli_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF report_overdue: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF suggest_live_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF issue_anchor_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF debt_anchor_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF triage_nondict_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
PROOF cli_today_invalid_off: killed by tests/entities.py, which the diff changed; green on the head and on an inert edit
```

Each also prints `ADVISORY <name> rule C: the mutant edits no line the diff added, so its kill pins a neighbour` (advisory, rc unchanged): the probe's diff range `origin/main...HEAD` is measured at the merged head. Null control (no pinned test passes with the fix reverted): the same spec in a detached copy of this head with `tests/entities.py` reset to `a25ac2e5^` (before the pins), `--cmd 'python3 driver.py'`, prints `SURVIVED NULL` and SURVIVED for all ten: `group_anchor_off, nonstr_owner_off, fetch_fail_off, routing_cli_off, report_overdue, suggest_live_off, issue_anchor_off, debt_anchor_off, triage_nondict_off, cli_today_invalid_off`.

**At this head, 1010bbc7cc.** The merge brings main's changes into `tests/entities.py` (`git diff --stat 4f95d4d0 1010bbc7cc -- tests/entities.py`: 363 insertions, 21 deletions). It leaves `tests/mutation_table.py` and `nightly.yml` unchanged. So the reviewer's harness was re-run here, by the same command and with the same specs from verdict/4130 b6a695b8.

- The driver alone prints `DRIVER: 0 red`.
- `python3 tools/audit/seat/mutant_run.py --spec spec1+spec2 (31) --cmd 'python3 driver.py'` gives rc 0: `SURVIVED NULL` and `KILLED` for all 31 (`grep -c '^KILLED'` prints 31). That covers each of the ten verdict survivors: group_anchor_off, issue_anchor_off, debt_anchor_off, routing_cli_off, cli_today_invalid_off, report_overdue, suggest_live_off, nonstr_owner_off, fetch_fail_off and triage_nondict_off.

`mutant_run.py --probe` over those ten produced no `PROOF` line at this head, so the probe did not measure them:

- `--probe --diff 2d1d24a48c...HEAD --spec spec10.json --cmd 'python3 driver.py'` printed `VACUOUS <name> rule A: killed by no tracked file` for each of the ten. The reviewer's driver lives outside the tree.
- With the tracked script as the killing command (`--cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'`, the default git-archive copy), the probe printed `VACUOUS <name> rule B: the killing check fails on the unmutated head (UNMEASURED on this host (linux): the command exited 1 on the unedited tree)` for each of the ten. Control: run by hand in a `git archive HEAD` copy, `tests/entities.py` exits 1 after the S5 section, printing a git argument-usage text. In the checkout it prints `ALL 2931 ENTITY CHECKS PASSED`, rc 0. The script needs a git checkout.
- The probe's other mode, `--in-place`, runs `tests/entities.py` once per mutant plus a baseline and an inert edit. That is twelve runs of about 30 minutes each on this host, so it was not run.

The kill evidence for the ten is therefore the reviewer's own harness above, re-run at this head.

**Earlier heads.** The sections below record them.

The added lines are under `tests/` and `.github/`, which `mutant_run.py --diff` does not draw, so they are mutated by hand. This repair runs the **reviewer's** harness, not this seat's. That is the driver `evidence/driver.py` and the specs `evidence/spec1.json` + `evidence/spec2.json` from verdict/4130 b6a695b8, 31 mutants of the added lines of `tests/mutation_table.py`. The driver `exec`s verbatim, from the tree's own `tests/entities.py`, the survivor-writer block and everything from `_sv_main_src = …` to the token-mask block. Command: `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 driver.py'` (git-archive copy, `PYTHONDONTWRITEBYTECODE`).

Before, at the PR head 2b5e6275, the ten-mutant subset (`spec10.json`, the verdict's survivors with their `old`/`new` verbatim):

```
SURVIVED NULL
SURVIVED group_anchor_off
SURVIVED nonstr_owner_off
SURVIVED fetch_fail_off
SURVIVED routing_cli_off
SURVIVED report_overdue
SURVIVED suggest_live_off
SURVIVED issue_anchor_off
SURVIVED debt_anchor_off
SURVIVED triage_nondict_off
SURVIVED cli_today_invalid_off
```

After, all 31 (spec1 + spec2), at 12abae3199, whose tree a25ac2e5bf carries. 536c3d1b03 changes only a comment, and the driver at it prints `DRIVER: 0 red`:

```
SURVIVED NULL
KILLED age_ge
KILLED age_bound
KILLED gap_branch_off
KILLED expiry_le
KILLED scopes_true
KILLED writer_no_since
KILLED empty_live_off
KILLED nightly_empty_off
KILLED lowest_round
KILLED receivable_off
KILLED no_since_off
KILLED future_off
KILLED issue_zero
KILLED group_anchor_off
KILLED dash_off
KILLED main_unwired
KILLED equiv_off
KILLED reg_live_off
KILLED brief_anchor_off
KILLED reg_since_malformed_off
KILLED reg_owner_off
KILLED nonstr_owner_off
KILLED fetch_fail_off
KILLED routing_cli_off
KILLED report_overdue
KILLED suggest_live_off
KILLED report_rc
KILLED issue_anchor_off
KILLED debt_anchor_off
KILLED triage_nondict_off
KILLED cli_today_invalid_off
```

Each of the ten dies on the intended check and for the stated reason. This was read from the driver's `FAIL` line, one mutant per fresh archive copy:

- `group_anchor_off`, `issue_anchor_off`, `debt_anchor_off` change the trailing-text row from `[False, False, False]` to `[True, False, False]`, `[False, True, False]` and `[False, False, True]`. `debt:D3-s2x` resolves to seat s2, which covers `climate.py`.
- `nonstr_owner_off` reddens the owned-and-dated check with `TypeError: expected string or bytes-like object, got 'int'`, and `triage_nondict_off` with `AttributeError: 'str' object has no attribute 'get'`.
- `fetch_fail_off`: the live-roster check's last element reads `no roster readable at …`, not `fetching … from origin`.
- `routing_cli_off`: the board check gets `MUTATION TABLE REFUSED -- a cap that cannot fail: …` from the full table path, not the summary.
- `report_overdue` gets `(0 past 3 d)`.
- `suggest_live_off` gets `-> debt:D3-s3` for the pump_arbiter row.
- `cli_today_invalid_off` gets `TypeError: unsupported operand type(s) for -: 'NoneType' …` from `routing_report` on a None date, not rc 2.

The repair4 body said the spec held "the design's §6 targets plus every other added predicate". It did not: the ten survivors above were added predicates with no killing row. That sentence is withdrawn. The completeness claim this body makes is narrower and measured: every mutant in the reviewer's 31-mutant spec is killed.

The fix's own revert is unchanged from repair4. The routing checks run against the merge base's `tests/mutation_table.py` and `nightly.yml`, with the head's `tests/entities.py`, and go red: `routing_problems`, `nightly_routing` and `routing_report` are absent, `record_survivors() takes from 3 to 4 positional arguments but 5 were given`, and the Nightly step is missing. Workflow lines (`RUN_DAY`, the routing step, `set -euo pipefail`) cannot run locally. The `R.check` text pins them ("the nightly ledger push grades survivor routing on main after its report"), and CI's Nightly is their behavioural check.

## Null control

- Routing changes no count. `len(unpinned_sites(load_budgets(), inventory()))` reads 989 at the merge base and 989 at the head. `completeness_problems`, `ledger_form_problems` + `layout_problems`, `triage_problems` and `routing_problems` (offline) are each `[]` at the head.
- Design §6 null control, on the head tree with `--today 2026-12-05`: rc 0 with every row owned. Delete one owner (`accuracy.py:AccuracySample.from_dict GUARD_OFF bc58bfe0`, `since` 2026-11-30): rc 1, `…: unrouted since 2026-11-30, past 3 days`. Set one gap's `due` to 2026-12-04 (`boost.py:space_learning_frozen CMP_BOUND ad026ebf`): rc 1, `…: gap past due 2026-12-04 (owner debt:D3-s3)`. An empty register or an equivalent-only triage set passes: the routed tree's own equivalent rows carry no key.
- Assignment, not triage (design §5 reviewer control): `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/mutation_ledger/survivor_triage | grep '^[-+] ' | grep -v -e '"owner"' -e '"due"' | wc -l` prints 0. The same pipeline over `tests/mutation_survivors.json` with only `"owner"` excluded also prints 0.

## Figures

- After the merge of 0f8d28a7, at 3feac574e5: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --routing --today 2026-12-07` prints `MUTATION ROUTING @2026-12-07: 128 open, 128 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0; `m.nightly_routing('2026-12-07')` prints `LIVE GROUPS: 53` and that line, rc 0. Null control: origin/main 0f8d28a7's register has 128 rows, 0 carrying `owner` (`len(d)`, `sum('owner' in v for v in d.values())` over `git show origin/main:tests/mutation_survivors.json`); the head's reads 128, 128. Owners at 3feac574e5: `debt:D3-s3` 57, `debt:D3-s1` 51, `debt:D3-s2` 19, R11-MUTPIN-drift 1. `python3 tools/audit/enumerate.py d3-sites --state debt | wc -l` prints 221 (last field `debt:D3-s1` 87, `debt:D3-s2` 33, `debt:D3-s3` 71, 30 with an ordinal suffix). The figures below were taken at the previous heads and are kept as their record.
- Register rows and routed rows, base 130 / 0 -> head 130 / 130, from `python3 tests/mutation_table.py --routing --today 2026-12-06`, whose summary line is `MUTATION ROUTING @2026-12-06: 130 open, 130 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`. The base has no `--routing`, so the base figures come from `len(json.load(open('tests/mutation_survivors.json')))` and a count of rows carrying `owner` at f119b826. Gap rows, base 66 (all unowned) -> head 66 (0 unowned, 0 past due); triage rows by `verdict` under `tests/mutation_ledger/survivor_triage/**/*.json` read equivalent 170, gap 66 at both ends. The unowned count's null control is the base's 66.
- Owners at the head: `debt:D3-s3` 58, `debt:D3-s1` 51, `debt:D3-s2` 19, and one each for R11-MUTPIN-drift and -name-match. These count register rows only, by `collections.Counter(e['owner'] for e in load_survivors().values())`. The 66 gap rows are all `debt:D3-*`.
- `python3 tools/audit/enumerate.py d3-sites --state debt` gives 224 sites. Its last field reads `debt:D3-s1` 87, `debt:D3-s2` 33, `debt:D3-s3` 74, and 30 lines carry an ordinal suffix. `python3 tools/audit/enumerate.py --self-test` gives `SELF-TEST passed (167 arms)`, including the new arm that the per-seat filters partition `--state debt`.
- Live roster groups: `python3 -c 'import sys; sys.path.insert(0,"tests"); import mutation_table as m; print(m.nightly_routing("2026-12-06"))'` at the head prints `LIVE GROUPS: 57`, the summary line above, and rc 0. It read roster b85e56a065. The §7 stage enumeration covers groups whose brief matches `survivor_triage|mutation_survivors`: the receivable ones are R11-MUTPIN-climate, -binary-sensor, -pump-arbiter, -services, -frontend, -drift and -name-match, plus this group; R11-CARRY-FIXER-CONTRACT, R11-D3-MUTANT-SURVIVORS and R11-INSTR-SURVIVOR-LEDGER are closed.
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: FULL` (".github/workflows/nightly.yml changes the gate itself"). CI runs the full suite. Locally, `PYTHONPATH=tests/hastub python3 tests/entities.py` ran at c787b439. It printed `ok` for all six survivor-record checks, the two existing ones and the four added here, but it also printed one top-level red that my step caused: "mutation-ledger measures without a write grant and mutation-ledger-push writes only rows". At c787b439 the step called `tests/mutation_table.py --routing` inside the push job. aef5e4af replaces that call with `m.nightly_routing(...)`, and the check's three text conditions (`mutation_table.py --`, `run.sh`, `contents: write`, each absent from the job) all read absent at aef5e4af. Every other `FAIL` line in that log is a planted sub-arm of a harness (`a3:`, `a4:`, `hb:` …); `grep '^  FAIL' <log> | grep -v -E '^  FAIL [a-z0-9]+:[a-z_]+  \['` lists only that one line. A fresh run at aef5e4af had not finished when this body was written, so the whole-file result is CI's (MODE: FULL).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 3f27f27d60`: `Architecture score: dS +0.0000 NULL`. No production line changes.

## Red checks

Checks at `53da8adf` (the merge of origin/main `2ebc53eb34`). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` returned rc 0, with `ci predict` showing no closures, fast, governance or instrument red predicted. `python3 tests/structure.py` returned rc 0. `python3 tests/mutation_table.py --pin-killed --base origin/main` returned rc 0. `python3 tests/mutation_table.py --routing` returned rc 0. `python3 tests/doc_claims.py` printed `ALL 462 checks PASSED`. No red has been read on this head yet; CI is the authority.

Reds at head ad003b01 (run 48413813514). Each one was reproduced at origin/main 84b68dc9 in a worktree with no branch commits, so none comes from this diff:

- `tests / fast (3.14, 4/4)`, part of the owed `tests / fast (3.14)`: `tests/guard_pins.py` raises `KeyError: 'Buffer tank: 35 L'` in `_topology_pins` (line 6458). At origin/main 84b68dc9, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` raises the same traceback, and main's own push run fails the same job (run 48415691644, job 148708005882). This is main's red, not this diff's, and it is not fixed here. Cheaper detector: none owed from this PR; the red belongs to main.
- `gate`: the aggregate of the `tests / fast (3.14, 4/4)` red above. It is main's red.
- `governance / instrument-self-tests` (job 148700960562): owner ruling, relayed 2026-12-09 ~22:45Z: a red here never blocks a merge or a review, and it is not owed. Both failing steps reproduce at origin/main 84b68dc9. `python3 -I dev/audit/harnesses/owner_only_channel.py` printed `RESULT arms=48 failed=1` (`SCOPES null`). `python3 -I tools/audit/check_scopes.py --self-test --repo .` printed `FAIL D1 mode=cells`. This is main's red and is not fixed here.
- `tests / nightly-status`: main's known red, #4183. It is outside the owed set.

Red set from `python3 tools/audit/seat/merge_train.py owed-reds`; each red below was on a commit of this branch.

- `budget-raise-gate / budget-raise-gate` (run 48275963077, job 148222967346, at 76746dc1): the job was cancelled (`The operation was canceled.`), not refused; tvofi's approval is on this head 76746dc1. Re-run requested 2026-12-09. Not a finding of this diff. Cheaper detector: none owed, the gate re-reads the job when it concludes.
- `gate` (job 148222965517, at 76746dc1): the aggregate of the cancelled job above.
- `tests / nightly-status` (run 48259250972, job 148217381548): unrelated to this diff. It reads main's last scheduled nightly (run 48199695425, `slow` failed on main); the repair is in flight in #4183. Not a required context.
- `tests / closures` (job 145952155874, at 41603df593): `tests/entities.py` read `tests/mutation_survivors.json`, `tools/audit/check_scopes.py` and `tools/audit/enumerate.py`, three INERT files its committed `inert_reads` did not list. Repaired on the branch by 252865378b, 7660d78acd and b99148c015 (INERT_EXCEPT, closure recorded); green since. Cheaper detector: `tools/pr/prepr.sh`'s closures step reads the same comparison locally, but the owner's ruling runs prepr with `PREPR_SKIP_CLOSURES=1` because the step costs a full closure re-derive per run (tens of minutes); `closures-autofix` repairs the class in CI. Finding recorded, no further detector built.
- `tests / closures-autofix` (job 145970113130, at 41603df593): the same red, from the autofix job; outside the owed set.
- `pr-contract / pr-contract` (job 148065024725, at fdf34dff): the body did not name `tests / closures` from the branch's red history. Repaired by this body. Cheaper detector: `tools/pr/prepr.sh`'s body step (`policy_lint.mjs --pr-body`) runs the same rule; that head's body was set by the orchestrator's merge script without a prepr run. No new detector.
- `gate` (jobs 148070718346, 148086564985, 148070190698 at fdf34dff; earlier heads alike): the gate refuses while the code run at its head is still being judged, then re-judges at that head. It is not a defect of this diff. No detector applies.
- `tests / nightly-status` (job 147986529008): main's nightly slow-lane red, #4183; outside the owed set and not this PR's.

## Forward-carry

- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R11-MUTPIN-name-match. These are the §7 enumeration's live groups that have not handed off. Each brief gets this text: *A `gap` row under tests/mutation_ledger/survivor_triage carries two more keys, in the row's canonical sorted position (`--normalize` writes it): `"owner"` and `"due"`. `owner` is a live roster group's bare ID (e.g. `R11-MUTPIN-pump-arbiter`, never R11-MUTATION-SURVIVOR-ROUTING, which closes at merge, after which Nightly refuses the row), `issue:<N>`, or `debt:D3-s<k>` for the D3 seat in dev/audit/config/scopes.json covering the module. `due` is the time box's last day as `YYYY-MM-DD`. Once R11-MUTATION-SURVIVOR-ROUTING merges, tests/mutation_table.py refuses a gap row missing either key on every lane; a row written before that merge is routed by that group. A register row the group pins leaves with its owner. Control: `python3 tests/mutation_table.py --routing` exits 0 on your head after that merge.* Carry: R11-MUTATION-SURVIVOR-ROUTING
- R11-MUTPIN-climate (PR #4121) and R11-MUTPIN-services (handoff-body e7197fd7) have handed off and are frozen, and neither head writes a triage row: `git diff --name-status <merge-base> handoff/<topic> -- tests/mutation_ledger/survivor_triage` is empty for both. Carry: dismissed: no gap row to shape, and a handed-off head is not a carry destination.
- R11-D3-MUTANT-SURVIVORS is `done` at roster 9fe7641d (verdict note 1). Its gap rows are on main and are routed here under the merge-base rule. Carry: dismissed: closed group, its rows routed in this PR.

## Design-review notes

- Note 1 of verdict 8084d566 asks to re-run the §7 enumeration and carry only to live groups that have not handed off. Answered in `## Forward-carry`. Carry: dismissed: answered in this body.
- Note 2 says round discovery is circular as written. `live_groups` now resolves N from `git ls-remote origin 'refs/heads/handoff/audit-r*-roster'` (highest N) and then fetches that ref. Test (vii) pins both red arms and the newest-round choice: with r9 live and r10 newest and closed, it reads EMPTY. Carry: dismissed: built in this PR.
- Note 3 says each gap row's `due` is a seat's choice. The choice and its rule are in the routing paragraph above. Carry: dismissed: answered in this body.
- Note 4 asks for `vacuous_probe.py` at the fixer head. It printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`, so there is no rule A, B or C line to answer. Carry: dismissed: answered in this body.
- The open decision from design §2, whether a re-route after expiry may keep the same owner and only move `due` forward, is left to the orchestrator; nothing here depends on it. Carry: R11-MUTATION-SURVIVOR-ROUTING

- Carry 0 (from r11-ci-mutation-budget, body item 161aaefe) says the drain push does not re-record `max_unpinned_sites` down, because widening the ledger writer's grant beyond new `killed_by` rows and the survivor record is `pending owner confirmation`. Not built here. This PR leaves the grant as it is: `drain_write_set_problems` and `drain_push_problems` are unchanged, and the writer still modifies only `tests/mutation_survivors.json` in place, which now keeps `owner` and `since`. Re-recording the cap waits on that owner ruling. Carry: R11-MUTATION-SURVIVOR-ROUTING
- Carry 1 (from r11-mutpin-pump-arbiter, item 6038aa34) says a mutpin seat pins new checks in the `tests/features_<seam>.py` script its span belongs to, never in the frozen `tests/features.py`. Not built here, because this group pins no production mutant. Its checks are in `tests/entities.py`, the script that holds the survivor-record checks, and `git diff --stat 3f27f27d HEAD` names no `tests/features*.py`. `features_freeze.tree_refusals()` returns `[]` at aef5e4af. The rule binds the R11-MUTPIN-* groups that write pins, so it goes into their briefs, not this group's code. Carry: dismissed: no features script changes in this diff, and the rule binds the pinning groups
- Carry 2 (item 864d574d) is the `After: R11-CI-MUTATION-BUDGET` order. Re-measured for this fire: origin/main is still 3f27f27d, the merge base, so R11-CI-MUTATION-BUDGET has not merged. Its head `handoff/r11-ci-mutation-budget` is still 6a9531af, and `git merge-tree --write-tree 6a9531af aef5e4af` still exits 0 with no conflict. Nothing for this seat to build: whichever of the two merges second merges cleanly. The order is the merge seat's to hold. Carry: dismissed: no conflict at either order, and merge order is the merge seat's
- Carry 3 (item d660df31) is the merge order with R11-MUTPIN-pump-arbiter on the `pump_arbiter.py:hold CMP_BOUND 7549b59b` register row. Re-measured: `handoff/r11-mutpin-pump-arbiter` is still 95ab2fe8 and unmerged, and `git merge-tree --write-tree 95ab2fe8 aef5e4af` still prints `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`. Not built here. This PR cannot drop the row first, because before that pin lands the row is an open survivor and deliverable 4 requires it to be routed. Dropping it here would also move a site out of the register without its pin, which the brief forbids. The resolution stays the one stated in `## Friction`: whichever PR merges second takes the pin's side and drops the row, owner included. Carry: dismissed: the conflict resolves at the second merge, by the recipe in Friction
- Carry 4 (item dcf71ffa) is the design §7 addition of `tests/entities.py` and `tools/audit/enumerate.py` to this group's roster `files`. Not built: this seat may not write the roster (dispatch brief and fire note). Both paths are in this diff (`git diff --stat 3f27f27d aef5e4af`), so a relay or the orchestrator can add them with `roster_edit.py`. Carry: dismissed: a roster write, outside a fixer seat's grant
- Carry 5 (item d3950a78) is the gap-row `owner`/`due` text. The carry fold routed it to this group as well as to the MUTPIN groups. For this group it is already built: `owner_problem`, `_iso_day` and `routing_problems` enforce exactly that text, and the mutation proof above kills every arm. Every gap row this group's diff writes carries both keys (`routing_problems` offline is `[]` at the head). The text still owed to the other groups' briefs is the `## Forward-carry` line, which stays narrowed to its one target. Carry: dismissed: built in this PR; the forward text is the Forward-carry line

## Friction

- fixer.md: cost: the brief says `After: R11-CI-MUTATION-BUDGET`, but that predecessor has not merged. Its head is `handoff/r11-ci-mutation-budget` 6a9531af, the roster reads `not-started`, and the dispatch gave base 3f27f27d. Its diff touches `tests/mutation_table.py` and `nightly.yml` but neither `record_survivors` nor the `mutation-ledger-push` steps; its nearest hunk starts at the `slow:` job, 3 lines past this PR's insertion. `git merge-tree --write-tree 6a9531af HEAD` reports no conflict at aef5e4af. Carry: R11-MUTATION-SURVIVOR-ROUTING
- fixer.md: cost: merge order with R11-MUTPIN-pump-arbiter (`handoff/r11-mutpin-pump-arbiter` 95ab2fe8). That head deletes the register row `pump_arbiter.py:hold CMP_BOUND 7549b59b`, and this PR adds `"owner"` inside the same row, so whichever merges second gets a conflict in `tests/mutation_survivors.json`; `git merge-tree --write-tree 95ab2fe8 HEAD` prints `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`. Resolve it by dropping the row: the pin retires it, owner included. Carry: R11-MUTATION-SURVIVOR-ROUTING
- finding-propagation.md: cost: design §7 adds `tests/entities.py` and `tools/audit/enumerate.py` to this group's roster `files`, but the fire note forbids this seat to edit the roster. Carry: R11-MUTATION-SURVIVOR-ROUTING
- fixer.md: cost: this repair was done twice. The PR branch received the same INERT_EXCEPT repair (252865378b, d2a996e720, merged at 30b672d1, 2026-12-06 15:17Z) while this seat, dispatched for it at 41603df5, was running two `tests/entities.py` recordings of about 35 minutes each. prepr caught it only as a non-fast-forward against the PR branch. Carry: R11-MUTATION-SURVIVOR-ROUTING
- fixer.md: cost: `mutant_run.py --probe` cannot measure a kill by `tests/entities.py` in its default git-archive copy, because the script needs a git checkout and exits 1 on the unedited tree. That leaves `--in-place`, at twelve runs of about 30 minutes each, for ten mutants that the reviewer's out-of-tree driver kills in seconds. Carry: R11-MUTATION-SURVIVOR-ROUTING

- fixer.md: cost: the dispatch's setup line pins commit identity `hpo-fixer` while the brief's standing terms name `tvofi` (same email); this seat followed the setup line, so merge 9bcac193 is authored `hpo-fixer`. Its first cut (87245bf7) miscounted the dropped rows as seven; it was amended before handoff and the step ref moved by a lease-guarded non-fast-forward. Carry: dismissed: a record of this seat's run that changes no later stage's work

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none












