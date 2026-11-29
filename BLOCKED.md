# BLOCKED: R11-D3-JUDGE-RETAKE (seat A, fixer-r11-d3-judge-retake)

Question: which route should the three sysid carries take to R11-D3-PINS-sysid? pr-contract cannot route any token naming that group at code head e48f4bedab284484cf5b16777b4726109189fc08, so the handoff's prepr cannot come clean.

## The refusal

- `Carry: R11-D3-PINS-sysid` -> `UNROUTED`. `tools/audit/carry_audit.py`'s `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) refuses a lowercase segment, and `Dests.check` looks groups up exact-case. Every valid target prepr's `carry targets` line names for this group has a lowercase tail: R11-SEAM-cycle-reporting-p2 and R11-D3-PINS-{actuation,fabric,inputs,solver,sysid}.
- `Carry: #3921` (listed only by R11-D3-PINS-sysid, on `handoff/audit-r11-roster`) -> ci_predict: `CARRY BAD ... #3921 has no owner: no live roster group lists it`. `Dests.owned` is built from main's roster alone (`self.groups`), and main's `dev/programme/rosters/wave-r11-groups.json` has no R11-D3-PINS-sysid.
- A `dev/programme/carries/carry-3921.json` would give the stage a second destination once the roster lands (finding-propagation.md: "so no stage has two destinations"), so it is not taken.

## Options (none taken)

1. A `carry_audit.py` change (outside this group's files, and a grader, so a ci_predict BOOTSTRAP split): let `GROUP_TOK` admit lowercase tail segments, and/or build `owned` from the round roster's groups too.
2. Wait for the next stamp to land `handoff/audit-r11-roster` on main. `Carry: #3921` then routes, and the handoff proceeds with prepr re-run.
3. Another route the orchestrator names.

## State

- All work is done and on this ref: the sysid probes, the green null, 33 of 33 keys SURVIVED, and the positive control KILLED (`dev/audit/rounds/round11/D3/judge-retake/RESULT.md`).
- prepr at e48f4bed (PREPR_SKIP_CLOSURES=1): every step ok or skip except `ci predict`, which predicts the 3 pr-contract carry reds above. The earlier churn and policy_lint refusals are repaired: logs gzipped, README.md -> RESULT.md.
- The draft body is `BODY.draft.md`, with the carries written `Carry: #3921`.
- Seat B (`COORD.md`) also ran gates on this ref. COORD.md assigns the handoff to seat A.
