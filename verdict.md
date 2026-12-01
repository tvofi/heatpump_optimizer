Fix review: blocked 4f7c5d8afde51050d0bf0f4fa0c7bc7b9c184855 ci-red: required tests / closures, gate and pr-contract red at this head; closures red is closure.py no-copies on tests/ha_contract.py _release, inherited from main 19a1d2835f

bus-nonce: 2fb27761788be7521dec657e214afdbe

## Block

The head is red on required checks, so no merge verdict can be taken (C8). The red is not this PR's code, and it is not a defect of its harnesses.
- `tests / closures` (job 142339822683) fails at `python tests/closure.py no-copies`: `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release`. Neither file is in this diff. The same command exits 1 with the same line at the base 19a1d2835f, which is origin/main's tip (ev/base_no_copies.txt, ev/head_no_copies.txt). origin/main's own `gate` reads failure. The last main commit touching either file is f8e5c2f459 (merge of #3967).
- `gate` (142356277590) prints `FAIL tests / closures: failure` and `pr-contract / pr-contract: failure`.
- `pr-contract / pr-contract` (142354856904): `check \`tests / closures\` is red and \`## Red checks\` does not name it`.
Otherwise the review is complete and would read `merge`: mutation proof, finder's harness at both ends, nulls and figures below. A re-dispatch once main's no-copies red is repaired, and the body's `## Red checks` names it or it clears, needs only the live checks re-read at an unchanged diff.

## Findings

- main's `closure.py no-copies` red (`tests/ha_contract.py` `_release` duplicating `fault_log._release`, at 19a1d2835f) is inherited by every PR whose closures lane runs. It is the orchestrator's to repair on main; this PR cannot settle it. Carry: dismissed: main's own red, inherited at the base, outside this diff; orchestrator repairs main's lane

## Round

First round (review scope full, no prior reviewed head). Measured at head 4f7c5d8afde51050d0bf0f4fa0c7bc7b9c184855 from a detached worktree; base 19a1d2835fed10690e9dc59e99a2942c702c9fb9 (merge base and origin/main tip). `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.

## Evidence

- Diff: three files, `dev/audit/harnesses/r10_combi_tank.py`, `dev/audit/harnesses/r11_honest_starts_runs.py`, `dev/programme/delivery/3995.md`. No file under `custom_components/`, no `VERSION`, manifest, `RELEASE_NOTES.md`, golden or claim file changes (ev/cheap_checks.txt: 0 diff lines). `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- Merge: `git merge-tree --write-tree origin/main 4f7c5d8a` exits 0 (tree d2c0dfa71eaf14a1a5055d94041c213120fcd8a7). No conflict.
- Scope: `tests/closure.py select --diff <base>` prints `MODE: SCOPED -- 0 script(s) run, 36 scoped out.`; `tests/harness_headers.py`: ALL 112 HARNESS HEADER CHECKS PASSED.
- Step 1, mutation proof. There is no production line to delete. I mutated the harness arms myself, each on a scratch copy beside the original, which was then removed:
  - `refused` control schedule `np.full(..., max_electrical_power)` -> `np.zeros(...)`: all six controls read 0.000 kWh, `refused_dead_controls=6`, exit 1 (ev/mut1_control_zeros.txt). Killed.
  - `_refused_kwh` reading `_step_wood_refused` in place of `_step_buffer_refused`: all six controls read 0.000, exit 1 (ev/mut2_wood_ledger.txt). Killed. This confirms design note n2: the buffer node is the ledger the combi store books.
  - `gap` pause window `b - a <= 2` -> `<= 0`: the null reads `0 pauses on 0 of 6 days`, exit 1 (ev/mut4_gap_window0.txt). Killed.
  - The `exchange` round counter: the base copy is the unfixed counter. Base prints `exchange_rounds=0 null_rounds=0`; head prints `exchange_rounds=3 null_rounds=0` (ev/base_exchange.txt, ev/head_exchange.txt).
- Step 2, finder's harness at both ends: `r11_honest_dhw_runs.py combi` prints identical lines at the base and the head: `combined 0` and `hot-water steps under the floor 0` in all three arms, exit 0 at both (ev/base_finder_combi.txt, ev/head_finder_combi.txt). It is flat by design, because no solve path changes.
- Step 3, nulls, re-run at the head (Haswell default, `/opt/hpo/venv-ci`):
  - `refused`: 24 RESULT cells read `refused_kwh=0.000`. The controls read 112.090, 112.224 and 112.146 kWh. `unengaged_rounds0_combined_under_floor=11`, with 11 carrying hot water, each `space 0, dhw 0.6, shortfall 4.000e-01`. At four rounds every arm reads 0. `refused_dead_controls=0`, exit 0 (ev/head_refused.txt).
  - `gap`: cost 1.0 gives `0 pauses on 0 of 6 days`; null cost 0.0 gives `6 pauses on 5 of 6 days`; exit 0 (ev/head_gap.txt).
  - `scan`: duty-cycle 2 of 13 days [-3, -2], largest excess 0.0608. Modulating clamped 6 of 13, largest 0.1018. Null 0 of 13 for both. Exit 0 (ev/head_scan.txt).
  - All of these equal the body's Haswell figures.
- Steps 6 and 8, figures not re-derived: the per-kernel values for SkylakeX, Sandybridge and Nehalem (run under the Haswell pin only); the `stage` figure, which the body itself quotes as the design's; and the `tail` start/energy figures for carry 21. They stay the fixer's figures. None is a block, since no production code changes.
- Step 6, class: the PR builds no production shape. The body's carries are dispositions, measured above, not a fix over a seam set, so there is no enumeration rule to run.
- Step 9: the harnesses are built in this PR as the approved design's evidence plan (design/R11-DHW-CANDIDATE-STAGE e71dd640e2). They are the fixer's instruments, landing in the tree. The finder's harness for carry 20 is `r11_honest_dhw_runs.py combi`, run above.
- Step 10, forward-carry: Carry 1 and Carry 2 name the PR's own group R11-DHW-CANDIDATE-STAGE. Each names a pending ruling (orchestrator, owner), which `fixer.md`'s own-group exception allows. carry_audit resolves both on origin/handoff/audit-r11-roster.
- Steps 14 to 16: no budget, closure, ledger or golden figure moves. No actuator path is touched.
- Code read: the counter now wraps `DhwPlanner._build_dhw_requirements` at class level, counts `self is not planner_`, and restores in `finally`. `_refused_kwh` restores `simulate_step` in `finally`. kW times `dt_hours` gives kWh, matching `_step_buffer_refused = dT * C_buf`. The `__main__` change to `sys.exit(max(...))` keeps every other arm's exit at 0 (they return None).
- CI: `merge_train.py classify` reads `02:46:02 rc=1 RED 4f7c5d8afde51050d0bf0f4fa0c7bc7b9c184855 pending: none red: gate` (ev/classify.log). Job logs: ev/closures_job.log, ev/prcontract_job.log.

## Red checks

- `tests / closures`: inherited from main. The base reproduces it locally with `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` (rc 1), so it is not introduced here. The body's `## Red checks` reads `none` and does not name it. Note: root-cause-unanswered: tests / closures (body), cause on main outside this diff.
- `gate`, `pr-contract / pr-contract`: downstream of the above.
