Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Review: the four T3b heads (batch/r12-t3b 4ec73dcc2f)

You are the Fix Reviewer. Read `CLAUDE.md`, `dev/governance/roles/fix-review.md` and `dev/governance/rules/` and follow them.
Repository tvofi/heatpump_optimizer. `git fetch --unshallow origin; git fetch origin batch/r12-t3b`. Call the owner tvofi.
Change nothing in any pull request and post no comment. In RESOLUTIONS below, ignore what it says about #4858 and #4867.

| PR | new head (in batch/r12-t3b) | scope |
|---|---|---|
| #4857 | b570a55da75661b9d9bc6a610a07a7251110a6a1 | delta over 28cae1ef (verdict: refs/heads/probe/pre-4857-28cae1ef, merge) |
| #4842 | 0cef5d1fad7bce355aee96e1306a54a9d80546cc | delta over d7bd2488 (refs/heads/probe/pre-4842-d7bd2488, merge) |
| #4853 | 92f5094d8d119d2f7345235b01cc74578d380115 | delta over bc7a794f (refs/heads/probe/pre-4853-bc7a794f, BLOCKED class-open in supply_hold._held_for: say whether it still holds) |
| #4871 | 5d4f00ed0162e697406c25173ae47274480bdee9 | first review, the PR's whole patch |

A delta is the reviewed head's own patch against the new head's own patch (`git show --remerge-diff <new head>` for the resolution), plus every open finding.

Return, per pull request, as each one is done: an orphan commit holding verdict.md and ev/ (no host paths) on refs/heads/probe/pre-<pr>-<first 8 of the
new head>. verdict.md's first line is exactly `Fix review: merge <new head>` or `Fix review: blocked <new head> <class>: <why>`; every finding item
carries its `Carry:` line. A gate that is red or absent because its run was cancelled in the drain is not a block: state `pending-ci: gate`.
Then sign: check your inbox (topic pre-t3b) every 10 minutes for up to 3 hours. On `NONCE <pr> <32 hex>`: add `bus-nonce: <hex>` as the third line of
that verdict.md, change nothing else, push it with ev/ as an orphan commit to refs/heads/probe/rev-<pr>-<first 8 of the hex>.

---

# Conflict resolutions in the production stack

For the resolution reviewer. Each PR head has the batch below it merged in (first parent: the PR's head, second parent: the batch below). Read a resolution with
`git show --remerge-diff <stacked head>`: it prints only what differs from git's own merge.

Without our merge drivers installed, that output also shows `structure_budgets.json`, `closures.json` and `claimed_drift.txt`. Install them first:
`python3 tests/env_drift.py --install-merge-driver`.

The base under the stack is the stamped main 528a8c1ab8 with #4844, #4839 and #4834, all merged without a conflict. **T3a is published** in `batch/r12-t3a` (e8b3a1104b):

| PR | Stacked head |
|---|---|
| #4808 | cfd6c77fc547bbcf96dfb4e1c96b83611880307f |
| #4852 | fa69ae2fb1992634530fb69c4fd98d22a882fb55 |
| #4851 | ed8c4c7ad505dc2b705c7e92b5818afd11c4d273 |

T3b is built on top of it but not published: its five pull requests wait for their verdicts. Two are out of the stack: #4854 (blocked at dd75ca23, only for a missing stress measurement)
and #4872 (blocked at 95b3f25c, needs a repair). What I resolved for them is at the end.

## T3a

**#4808** has the merge seat's resolution (963aca414e) and its budget record (dc8039b0c3) under it. I resolved the same conflicts on my own and got the same files.
- `debugger.py`: the longer `.drift` import from #4808, and the `TYPE_CHECKING` block from #4860.
- `notifier.py`: `TYPE_CHECKING` kept for #4860. `timedelta` dropped: nothing in the merged file uses it.

**#4852**
- `tests/features_frozen_budgets.json`: `lines` set to 106190, the line count of the merged `tests/features.py`. The two sides said 106191 and 106224.

**#4851**
- `tests/golden/claimed_drift.txt`: both comment blocks kept. The six `coord_*` fixtures are moved by #4852 and by #4851, so each has one line with both reasons, separated by `|`.

## T3b

**#4857**
- `manual_plan.py`: imports only, the union of both sides. Every name is used.
- `tests/manual_plan.py`: both new tests and both calls kept.
- `tests/features_model.py`: both new sections kept, #4852's first.
- Run on the merged tree: `tests/manual_plan.py` passes.

**#4842**
- `tests/entities.py`: both sets of registry entries kept. Neither side adds a call that the other side's new entries match.
- `tests/wood_advisor.py`: both groups of checks kept.
- Merged by git, worth a look: `wood_fuel._scan_wood_night` now has #4842's `raw_heat_prices` and #4808's UTC comparisons.
- Run on the merged tree: `tests/wood_advisor.py` passes, 37 checks.

**#4853**
- `hybrid_source.py`, `cost_per_kwh` and `_available_step`: #4853's typed `EntryConfig` fields replace the raw config reads. #4842 changed the same lines only from `_finite` to
  `finite_float`, and the typed fields parse with `finite_float`.
- Two pin files for `sensor_value` kept (`c2259420`, `e3575faf`). Git took them for renames of the `_finite` pins that #4853 deletes. They are #4851's own.
- `claimed_drift.txt`: #4853's claim and its comment kept beside the ones from T3a.

**#4858**
- No conflict.
- This PR adds three metrics to `structure.py`, so the budgets must be judged by a run on this tree.

**#4867**
- `claimed_drift.txt`: comment blocks kept. `coord_dhw` and `coord_all_features` now carry three reasons each.

## Changed by a merge driver, not by hand
- `tests/structure_budgets.json`: each side's change added up. `tests/structure.py` on the finished tree is the check.
- `tests/closures.json`: file lists merged as sets.

## Waiting: #4854 and #4872

These apply again when the two return, and must then be read against their new heads.

**#4854**
- `pump_arbiter.py`: one import line, with both `log_latch` (#4854) and `manual_plan` (#4857).
- `tests/entities.py`, the list of allowed log lines: #4854 removes five entries and #4860 two. All seven are gone; `circulation.command` and `disinfection.release` remain.
- `coordinator.py`, the end of `_async_update_data` (with #4872): #4854's hand-back runs first, then the disinfection follower, then `_refresh_task = None`, where #4872 puts it.
  **To check:** the refresh handle is now still held during the hand-back, so a shutdown at that moment can cancel it. #4854 cleared the handle first. #4872 already accepts the same
  for the follower.

**#4872**, with #4853 above it
- `coordinator.py`, `_whatif_solve`: #4872 moves the hybrid source forecast out of this method and into `_capture_whatif`. That stays.
- `coordinator.py`, `_capture_whatif`: **a line neither PR wrote.** #4853 replaces every `entry_reader(...)` for the coordinator with `_live_reader(self)`, so the moved line becomes
  `_live_reader(coord)`. Without that, one reader is built the old way with nothing to show for it.
- `tests/seam_map.json`, with #4858: both new entries kept, `predicted_next_room_temp` and `_capture_whatif`.



End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t3b`