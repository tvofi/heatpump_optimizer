# record: round 11 objective record under decision 0018

Adds `dev/audit/yardstick/round11/OBJECTIVE.json`, round 11's objective record (orchestrator.md section 9; decision 0018 section 6), keyed as `dev/audit/yardstick/round10/OBJECTIVE.json` is (`_rule`, `round`, `window`, `roster`, `tree`, `terms`). Each of the 13 terms of `dev/audit/config/objective.json` holds either a `value` with the tracked command that printed it, or `no_read` with `would_read` and `builder`. No figure is carried over from round 10's record or from another seat. Window: v10.0.0 (13cbe48de4, 2026-11-15T05:22:47Z), round 10's closeout stamp, to origin/main b29766d502 (2026-12-20T07:36:57Z). Round 11 has no closeout stamp at that tip. Roster: origin/handoff/audit-r11-roster at b175b825ac. The record is data only. It changes no production code, no budget and no policy file, and it is INERT under `tests/closure.py`'s `dev/audit/` prefix, like round 10's record. Leaves no issue closed.

## Head

c3e4829c60e9881d01e8d5a91eaa1d9067c1075a, the first-parent child of b29766d502e072e96fafb72f09778f3cc04d7bbe (origin/main when measured, unmoved at 2026-12-20T08:28Z). All commands ran at that tree, e02e84f7ba.

## Mutation proof

n/a: no executable line is added. The diff is one JSON data file that no gate script reads (`closure.py select` prints `MODE: SCOPED -- 0 script(s) run, 43 scoped out`).

## Null control

Per term, the control is the field the term does not carry. Each of the 13 terms has exactly one of `value` or (`no_read`, `would_read`, `builder`): 7 values and 6 no-reads, checked by a key test over the written file. The key order equals round 10's record, and the term order equals `objective.json`'s `terms`. Both are checked by `python3 -c` comparisons that printed `True True`. A term whose enumerator printed `unread` is recorded as `no_read` with the printed line: `product_green` and `tokens_per_change`. A term whose enumerator refused its input is recorded the same way: `operation`. None of those is recorded as a value.

## Figures

- regret value: `python3 tools/audit/regret_oracle.py grid --repo . --jobs 2`
- generality value: `python3 tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/product-reads/generality.tsv --repo . --jobs 1`
- generality denominator (beside): `python3 tools/audit/check_scopes.py --repo . --ref b29766d502 --population`
- operation no_read (the refusal): `python3 tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1`
- first_pass: `python3 tools/audit/seat/flow_metrics.py --repo . --window 2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json --prefix R11-` and `python3 tools/audit/seat/review_strength.py --repo . --window r11=2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json`
- lead_time, closure_slip, unexamined values, and the product_green and tokens_per_change unread lines: `python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11`, after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`
- production merges in the window (beside injected and unexamined): `python3 tools/audit/machinery_ratchet.py --measure --repo . --head b29766d502 --window 633`
- merges in the window: `git rev-list --first-parent --merges --count v10.0.0..b29766d502`
- releases in the window: `git tag --contains v10.0.0 --merged b29766d502 -l 'v*' | grep -vx v10.0.0 | wc -l`
- roster groups: the length of `groups` in `git show b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json`

## Red checks

none

## Forward-carry

none

## Friction

- dev/governance/roles/orchestrator.md: cost: on three passes, `round_metrics.py produce` aborted on one run's job listing (`repos/tvofi/heatpump_optimizer/actions/runs/49470039378/jobs: HTTP 502 Server Error`, plus one connection reset). Because one run aborts the whole pass, `product_green` stays unread for the window: 16 of 38 concluded runs had no job listing. The record names this as its no_read. Carry: dismissed: recorded in the term's `builder` field of the record, which the round-12 evaluator reads

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
