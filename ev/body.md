R11-DHW-CANDIDATE-STAGE (roster group; no issue, so none is closed). It is built on the approved design `design/R11-DHW-CANDIDATE-STAGE` e71dd640e2 (`Design review: approve` at `design-verdict/R11-DHW-CANDIDATE-STAGE` b29e5c26a9). The findings rest on outside pull request 3529, Bankaifan's work, with thanks: the settle, the clamped tail and the figures quoted as the contributor's are theirs, read as data. Cut from origin/main 19a1d2835f. **No file under `custom_components/` changes.**

The design builds no production shape. Each carry either did not reproduce (#3849 case 6), reproduced with no heat refused and no hot water on the counted step (carry 20), or stopped on a second owner (carries 21 and 22). This pull request lands the design's evidence plan, so the record can be re-run:

- **`dev/audit/harnesses/r10_combi_tank.py refused`** (carry 20, design evidence item 1). It reruns `r11_honest_dhw_runs.py combi`'s three solves (a start priced, cannot duty-cycle, unengaged), each at the exchange's four rounds and at zero rounds (the null). It replays the solver's last `simulate_trajectory_with_dhw` call on the published pair and prints the kWh the store refuses at its rating. The ledger is the buffer node's `_step_buffer_refused`, because a combi store is the buffer node and `store_step`'s refused term is not the one it books (n2). Beside that it prints the combined steps under the floor by `r11_honest_dhw_runs.low()` itself, how many of them carry hot water, and each counted step's index, levels and shortfall (n5). The control is hot water at `max_electrical_power` on every step. The arm exits 1 when a control refuses nothing or no recorded call matches the published pair.
- **`r10_combi_tank.py exchange`'s round count** (n1). Since pull request 3805 the rounds build on a planner of their own, and the handed-in one only commits. The arm wrapped the handed-in planner, so it printed 0 rounds for the exchange and for its null alike. It now counts builds by any planner other than the handed-in one.
- **`dev/audit/harnesses/r11_honest_starts_runs.py scan`** (carry 22, item 2). This is the `descents` solve at price phase 30 over outdoor means of -8 to 4 degC. Per install it prints the days where the two-descent solve scores above the better of its arms by more than 1e-4. The null is the empty pair, whose three arms must ship one plan; the arm exits 1 on a null day that differs.
- **`r11_honest_starts_runs.py gap`** (#3849 case 6, item 3). The `descents` house is made on/off at a 0.53 kW floor, with no duty switch, at outdoor means of -4 to 6 degC. It counts one- and two-step pauses between running steps of the published combined draw, at a start price of 1.0 and at 0 (the null). It exits 1 when the null reads no pause.

Alternatives, as the design ruled them: the contributor's settle pass as written at 1f9daef4d9 (the walk refuses 0 kWh, so the trim would remove heat the store accepts); a final pick of the two descents inside this seam (it belongs to `_co_optimize`'s state and doubles its solves); a tail shipped under the floor (it changes `project_planned_levels` in `thermal_model.py` and needs a write surface that ends a run inside a step). No golden moves and no claim line is owed: no solve path changes.

## Head

`ab27c2fd856754e289f10ed1210642a0c55e42b1` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`ab27c2fd856754e289f10ed1210642a0c55e42b1` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`ab27c2fd856754e289f10ed1210642a0c55e42b1` merges main `c037279` into the previous head: an automatic merge by the orchestrator, no resolution (main took hotfix #3989 (no-copies collision); the inherited closures red needs main in the merge). The reviewed code is unchanged.

`4f7c5d8afde51050d0bf0f4fa0c7bc7b9c184855` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/3995.md`. The authored code head is `91ede018b2f82fa2d3f9a7a03b33ca9b3b19df2d`.

`91ede018b2f82fa2d3f9a7a03b33ca9b3b19df2d`

Merge base and origin/main tip: 19a1d2835fed10690e9dc59e99a2942c702c9fb9, read 2026-12-01T00:49Z. `git merge-tree --write-tree origin/main HEAD`: clean. Every figure was taken on Linux, `/opt/hpo/venv-ci`, `PYTHONPATH=tests/hastub:custom_components:tests`, and re-run under each of the four OpenBLAS kernels through `tools/audit/seat/cloud-setup.sh --kernels` (n3). Where the kernels disagree, the per-kernel values are given.

## Mutation proof

Each mutant was a scratch copy of the harness, run whole; the head copy was restored and unchanged.
- `refused`: the control's schedule `np.full(dhw.size, model.params.max_electrical_power)` was replaced by `np.zeros(dhw.size)`. Every control then read 0.000 kWh, `refused_dead_controls=6` printed, and the exit went 0 to 1.
- `scan`: the null's pair `(0.0, 0.0)` was replaced by the priced `PAIR`, run on the duty-cycle install. It printed "null (empty pair) days whose arms ship different plans 12 of 13", and the exit went 0 to 1.
- `gap`: the null's solve was run at cost 1.0 instead of its loop's 0. It printed "cycling cost 0.0: 0 pauses on 0 of 6 days", and the exit went 0 to 1. A first mutant that changed the loop's tuple raised `KeyError` instead; that was a crash, not a kill, so it was replaced by this value mutant.
- `exchange`'s round count: the base's copy of the arm (`git show origin/main:dev/audit/harnesses/r10_combi_tank.py`) is the unfixed counter. It prints `exchange_rounds=0` and `null_rounds=0`. The head prints `exchange_rounds=3` and `null_rounds=0`.

The diff adds no `.py` line outside `tests/` and `dev/`, so prepr's diff-mutant draw is empty.

## Null control

- `refused`: zero exchange rounds. The unengaged solve then ships 11 combined steps under the 1.0 kW floor, all 11 with hot water on, each 0.40 kW short (hot water 0.6 kW, space 0). That is the double heating the exchange removes, and the detector reads it. At four rounds the same solve ships 0 such steps on all four kernels. The p_max control refuses 112.090, 112.224 and 112.146 kWh in the three arms on every kernel, so the ledger is live.
- `scan`: with the empty pair, the three arms ship one plan on 13 of 13 days for both installs.
- `gap`: with no start priced, the detector reads 6 pauses on 5 of 6 days (Haswell) and 5 on 5 of 6 (SkylakeX, Sandybridge, Nehalem).
- The unmodified tree: no production file changes, so every arm's solve is the base's solve. `tests/closure.py select` prints `MODE: SCOPED -- 0 script(s) run`.

## Figures

- Carry 20, the heat the walk refuses at the store's limit: 0.000 kWh in 24 of 24 cells (three arms x four and zero rounds x four kernels). Command: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r10_combi_tank.py refused`
- Carry 20, `low()`'s combined count at four rounds: 0 in every arm on all four kernels. Command: the same. The finder's arm agrees on all four kernels (`combined 0` on each line): `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_honest_dhw_runs.py combi`. The design's Darwin/Accelerate box read 1 for the unengaged arm: a space-only step 1.07e-6 kW under the floor, inside `low()`'s 1e-9 slack. That is a solver-tolerance residue, so the count is per platform, and no Linux kernel ships it.
- n1, rounds the exchange takes on the `exchange` day: head 3, null 0; base copy 0 and 0. Command: `python3 dev/audit/harnesses/r10_combi_tank.py exchange`
- Carry 22, days where both descents score above the better arm (> 1e-4), at the Haswell default: duty-cycle 2 of 13 (-3 and -2 degC, largest excess 0.0608); modulating clamped 6 of 13 (largest 0.1018); null days that differ 0 of 13 for each. Command: `python3 dev/audit/harnesses/r11_honest_starts_runs.py scan`. Per kernel: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_honest_starts_runs.py scan` reads, duty-cycle then modulating clamped: SkylakeX 3 of 13 (adds 2 degC) and 6 of 13 (largest 0.1127); Haswell 2 and 6 (0.1018); Sandybridge 2 and 3 (-6, -5 and 0 degC; 0.1021); Nehalem 2 and 3 (0.1018). The null reads 0 of 13 for every install and kernel. The finding reproduces on every kernel, and its day count is per kernel.
- Carry 22, per stage call: the design's `stage` figure (0 of 21 calls above the first plan alone) is quoted as the design's own. It was not re-taken here. Command: `python3 dev/audit/harnesses/r11_honest_starts_runs.py stage 1 0`
- Carry 21, the start count of the combined draw with the tail allowed and refused: 5.00 against 5.00 on all three installs and the combi fixture, on all four kernels, so the tail saves a start in 0 of 4 cells. The design's energy figure for the modulating clamped install (26.23 against 26.04 kWh) is Haswell's alone. SkylakeX reads 26.06 against 25.81, Sandybridge 25.98 against 25.99, and Nehalem 25.98 against 25.98, so the tail's energy cost is not quoted as a general figure. Command: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_honest_dhw_runs.py tail`
- #3849 case 6, one- and two-step pauses between running steps at a 1.0 start price: 0 on 0 of 6 days on all four kernels. Command: `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_honest_starts_runs.py gap`
- Scope: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 0 script(s) run`. The always-run scripts all pass: `python3 tests/harness_headers.py`, `python3 tests/layout.py`, `python3 tests/closure.py selftest`, `python3 tests/env_drift.py --claims-only origin/main`.
- Structure ratchet passes: `PYTHONPATH=tests/hastub python3 tests/structure.py`
- Predicted CI reds: none. Command: `python3 tools/pr/ci_predict.py --base origin/main`

## Architecture score

`python3 tools/audit/archscore/score.py --diff 19a1d2835f`: `Architecture score: dS +0.0000 NULL`. No production file changes.

## Red checks

`tests / closures` was red at head 4f7c5d8a: `python tests/closure.py no-copies` reported `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release`, a name collision between a test file and a production symbol that this pull request does not touch (it changes no production file and no tests/ha_contract.py). It is green at the current head after the merge of origin/main. The cheaper detector is `python3 tests/closure.py no-copies` in prepr, which already runs it; the standing cost is nil, and it could not have caught a collision that arrived on main after this branch's prepr. Carry: dismissed: inherited from main, green at the current head
- `pr-contract / pr-contract`: red at this head until the body named the inherited `tests / closures` red; a body-only defect, green after the body edit. Cheaper detector: `policy_lint.mjs --pr-body` with the range red-history before handoff, already in prepr. Carry: dismissed: body fixed, green at this head

## Forward-carry

- Carry 0 (carry 20, item b2ce461c, the settle and the unengaged combi double heating): closed on the measurement. The walk refuses 0 kWh in every cell, engaged and unengaged, with the control live. On these four kernels the unengaged solve ships no combined step under the floor. Where a platform ships one (the design's Darwin box), it is a space-only step within solver tolerance, not double heating. The `refused` arm re-runs it. Carry: dismissed: measured, nothing owed (design Decisions routed, decision: orchestrator)
- Carry 1 (carry 22, item 1ecbd3b9, the two-descent solve above an arm alone): it reproduces on every kernel: 2 to 3 of 13 duty-cycle days and 3 to 6 of 13 modulating-clamped days, with the null at 0. Per stage call the candidate stage already ships the lower plan (the design's `stage` figure). The excess enters through what later calls are handed: the hot-water re-plans and `HeatPumpOptimizer._co_optimize`. That is a second owner, so this group reports and stops, and the `scan` arm re-runs it. Routed to the co-optimisation seam; no live receivable group holds it. Carry: R11-DHW-CANDIDATE-STAGE (decision: orchestrator, the design's Decisions routed)
- Carry 2 (carry 21, item d364f59d, the clamped tail): this is the stop the owner's 2026-11-30 ruling asks for on a second owner. The tail saves a start in 0 of 4 cells on four kernels. Shipping it under the floor changes `project_planned_levels` (`thermal_model.py`, not this seam) and needs a write surface that ends a run inside a step. It would move the four pinned checks the design names in tests/features.py's R10-DUTY-SWITCH-PLANNER-PRICE block. Carry: R11-DHW-CANDIDATE-STAGE (decision: owner, the design's Decisions routed)
- Carry 3 (#3849 case 6, item 3849-case-6): it does not reproduce on the synthetic on/off install at this base. No pause of one or two steps ships at a 1.0 start price, and the null reads 5 to 6. A replay of the reporter's own house needs a diagnostics bundle the tree does not hold. The `gap` arm re-runs it. Carry: dismissed: not reproduced at this base (design Decisions routed, decision: orchestrator)
- Design notes n1, n2 and n5: built here, in the `exchange` round count, the `refused` ledger and the per-step shortfall lines. n3: every figure above was re-run under the four kernels. n4: Bankaifan and pull request 3529 are credited in each commit message and in this body. Verdict notes dr1 to dr3: the design-stage citations; this body cites no `tests/features.py` line number. Carry: dismissed: built in this pull request

## Friction

none




