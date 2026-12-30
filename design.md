# R13-PLAN-one-date: one closing date from one tool

Read at `origin/main` dfbf802919299ce411797f86236c64797bddbb83. Predecessor: the derived-done group (`handoff-wip/r13-derived-done` fef53619c5), which moves
`tools/audit/seat/roster_lib.py` and `tools/audit/seat/roster_edit.py`; this group starts after it merges. No finder harness: the
report is the owner's brief, the harness is `one_date.py` beside this note. Nothing merges before v12.0.0 is tagged.

**Owning seam.** `tools/plan/replan.py`. It alone computes the date. `tools/audit/seat/plan_page.py` and `tools/release/stamp.py`
call it and hold no arithmetic. Today the page shows `summary.closure`, a schedule end with no span, and the stamp tool reads no plan.

## The shape

New in `tools/plan/replan.py`:

- `closing_facts(repo, ref, at) -> dict`: the roster at `at` and over the 72 h before it, from the roster ref's git history; the merges on main
  with first commit and merge time, from git; main's run results from `tools/plan/durations.json` (new key `main_ok_72h`, written by
  `--measure-ci`). No network, as now.
- `closing(facts) -> {date: (D1, D2) | None, why, next_attempt, parts, earliest, rule}`. D1 never exists outside the pair.
- `closing_text(now, yesterday) -> str`: the only formatter. "most likely D1, 80 % by D2, N days later than yesterday because <cause>".
  A day name only; a clock time only inside the next 24 h.
- `plan["closing"]`, and `--closing-date` to print it. Yesterday and "passed twice" are the same function run on older commits, so
  no state is stored.

The page prints `closing_text` in its header tile and drops `summary.closure` there. `stamp.py --round-close N` prints the last date shown and
the hours it missed by; it refuses nothing on it. `summary.closure` stays what it is, the end of the schedule, for the scheduler's own checks.

**The rule.** O is the open groups that are neither post-closure nor discharged. I and X are the groups that entered and left O in 72 h.
C is the closing work: 3 h (`closure_lead_minutes` + `stamp_lead_minutes`) plus the failed runs on main expected before one passes, 1 h each.

1. Roster: (O + I) / (X / 72) + C.
2. List: the longer of O / ((X - I) / 72), new work scheduled at its 72 h rate until the list is empty, and the longest open chain x the median hours
   from first commit to merge x merges per group x (1 + repair rate); then + C. The slots are not a separate input: slots = merges x lead / 72
   (Little's law), so a simulated list empties at the measured rate, and the order matters only through the chain.

D1 is the later. D2 is now + 1.65 x the hours to D1. When the parts differ by more than a third, the text gives both ends.

**No date**, with the reason and the next 6 h point, for each of the seven reasons in the brief. Four are read from today's roster and git, "passed twice" from history.
Two have no marker anywhere in the tree and need one: `resume.checked` on an unfinished group (the main SHA it was checked at) and a top-level
`closure_audit` (`open` or `done`), both written by `roster_edit.py` and read through one `roster_lib.py` view each. An absent marker reads as not checked.

**A changed rule.** `CLOSING_RULES` holds old and new under a name; both run on the same roster. If they differ by more than 12 h both are shown,
until `CLOSING_REVIEWED` names the new rule with the SHA of a `design-verdict/` commit.

**Invariants.** One producer. No D1 without D2. No date without its inputs. Same inputs, same bytes. `build_plan`'s output is unchanged but for the new key.

## What the back-test says (two rounds, however many points; `tables.txt`)

Rounds 10 and 11, every 6 h with a full 72 h behind it: 110 and 107 points. Truth: the tags v10.0.0 and v11.0.0. Hours of typical miss on the same points
(table F, points where part 2 answers), and the share the 80 % date held with its factor fitted on the **other** round:

| rule | r10 middle | r10 last 5 d | r11 middle | r11 last 5 d |
|---|---|---|---|---|
| remaining / 72 h rate | 320 (0.88) | 34 (0.92) | 321 (0.69) | 22 (1.00) |
| part 1 | 260 (0.67) | 41 (1.00) | 251 (0.76) | 19 (1.00) |
| part 2 | 126 (0.76) | 166 (1.00) | 109 (0.73) | 26 (1.00) |
| later of both | 126 (0.76) | 166 (1.00) | 109 (0.73) | 37 (1.00) |
| no roster: other round's median left | 176 (0.82) | 166 (1.00) | 163 (0.61) | 314 (1.00) |

- The rule beats the simple one in the middle of both rounds and loses to it in the last five days of both. The simple rule's date was too early at every middle point.
- In the middle it beats a constant that reads no roster by about 50 h (two rounds). Its first date is off by about five days there: D2 is the date to plan on.
- Part 1 is never the later in the middle; it only adds 11 h of miss in round 11's last five days. It is kept because the brief asks for two parts.
- Refusals: round 10 had a date at 15 of 110 points and none in its last five days, all 20 refused for unmarked carries; round 11 at 45 of 107.
  The dates it refuses for a carry were worse (middle points: miss 161 h against 121 h, 338 h against 57 h),
  but they also lay further from the end (median 446 h against 389 h left, 543 h against 216 h), so the carry itself is not shown to be the cause. "Passed twice" and "fewer than five batches" never fired.
- As designed (table H): the 80 % date held at 0.80 of round 10's dated points and 0.93 of round 11's. D2 lies about 254 h and 91 h beyond D1.
- SEEN constants, chosen with these rounds in view: 1.65 (the 80 % factors were 1.64 and 1.62) and the 0.1 floor on main's pass rate. So table H is in sample; table D is the
  cross-round test (factor 1.37 each way: 0.73 for round 10, 0.82 for round 11). All others are given by the brief or `durations.json`.
- Ablation (table F): without the chain, round 11's middle goes from 109 h to 137 h and holds 0.59 (its last five days go from 26 h to 20 h), round 10's miss does not move; without the repair rate 109 h to 120 h;
  the closing work moves the miss by 12 h at most, either way.
- Not tested: "not checked" and "closure audit open" (no record in these rounds), and the present batch way of working, which exists only in round 12.

## Alternatives

- **The simple rule alone.** Rejected on the middle points above. Switching to it near the end would need a threshold fitted on two rounds.
- **Part 2 alone.** As good or better at every cell. One rule less; a question for the owner, below.
- **A full simulation of slots and batches.** Little's law gives the same end from measured rates, without a duration per group.
- **`summary.closure` with new work added.** It prices groups by size hours from round 10 and has no span.

## Sibling sites (`git grep -nE 'summary.*closure|expected_arrivals' tools`)

`plan_page.py` header, stamp line and next-round pane: move to `plan["closing"]`. `tools/audit/seat/round_metrics.py` `closure_slip`: read D1, or the metric
measures a figure no longer shown. `tools/audit/seat/sweep_gantt.py`, `tools/audit/seat/gantt_drift.py`, `tools/audit/seat/plan_audit.py`: compare schedules, stay on `summary.closure`.
`expected_arrivals` and `inflow_groups_per_hour` (0.4, set by hand) go: the measured rate replaces them. No D12 setup is touched.

## Evidence plan

1. Failing test first, in `replan.py`'s own `--self-test` (run by `.github/workflows/governance.yml`): the 13 cases of `one_date.py --self-test`, one per refusal, each with its null.
2. Harness: `one_date.py --test` at both ends. The production function must give table H's figures on `points.json`.
3. Null control: a plan drawn without `--closing-date` is byte-identical but for `plan["closing"]`.
4. Mutation targets: the `max` of the parts, each refusal's bound, the 24 h clock bound, the pair in the formatter. No golden moves; no claim file.
5. `stamp.py` self-test: a round close prints the miss, and a plan that cannot be read does not stop the stamp.

**Hot files, serial position.** `replan.py`, `plan_page.py`, `stamp.py`, `roster_lib.py`, `roster_edit.py`: after derived-done, alone in its lane. The two markers land first, as
part 1 of two. Owed: every open group needs `resume.checked` before the first date appears.

**Open for the owner.** Part 2 alone, or the later of both as briefed? The note builds the later of both.
