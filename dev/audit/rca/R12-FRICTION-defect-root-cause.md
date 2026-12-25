# RCA: recurring friction `defect-root-cause.md` (#4793)

Date: 2026-12-25. Key: `.claude/rules/defect-root-cause.md` (source `dev/governance/rules/defect-root-cause.md`).
Window: `v10.4.22..771c3df737`, 138 merged pull requests, 10 release cycles.
Entries: `dev/audit/rca/r12-friction-keys/entries.txt`.

## 1. The count

`node tools/policy/policy_lint.mjs --stats --since v10.4.22` reads the key at 3 pull requests, one entry each:

- #4775 and #4787: the brief asked for a `## Red checks` answer on a check (`governance / instrument-self-tests`,
  `tests / nightly-status`) that `merge_train.py owed-reds` does not print. The rule asks an answer for that
  set only. Both seats followed the rule and said so.
- #4344: `failure_logs.sh` exited 2 in a cloud seat, because it reads the head with `gh pr view` (GraphQL),
  which that seat's proxy refuses. The seat read the check runs over REST.

## 2. Cause

- **The first two are one mechanism:** a hand-written brief carried an obligation the rule had dropped on
  2026-11-07. The dispatcher's own line is right: `OWED_REDS_LINE` in `tools/audit/seat/cloud_dispatch.py`
  names `owed-reds` as the set.
- **The third is a tool's read, not the rule.** The body logs it as an instance of P824
  (`dev/programme/triage/r11-roundend.md`). The call is still there (`failure_logs.sh`, the `HEAD=` line).

## 3. Process state

The briefs: **(b)**. The rule and the generated line exist; a brief written by hand did not follow them.
The tool: **(d)**. It was written for a host with GraphQL, and the seats moved.

## 4. Cost test, per release cycle

Each entry cost its seat a sentence; no re-run and no block is recorded in the three bodies. No time was
measured, so none is claimed. A lint over hand-written briefs would read text outside the tree. Refused.

## 5. Countermeasure

**Recorded refusal** for the briefs: the rule already gives the answer, and both seats reached it. The REST
read in `failure_logs.sh` stays with P824.
