# R13-PLAN-one-date, version 3: a list of what is left, no date

Base `origin/main` dfbf802919299ce411797f86236c64797bddbb83. Starts from 471e94ebb5d and its review 9690d57c46. Predecessor: derived-done (`handoff-wip/r13-derived-done`
fef53619c5); this group starts after it merges, and nothing merges before v12.0.0. Working model: `facts.py`, its output `facts.txt`.

**Owning seam.** `tools/plan/replan.py` produces the facts; `tools/audit/seat/plan_page.py` alone draws them; `tools/audit/seat/plan_public.py` publishes the same bytes.

```
roster ref --show_roster--> replan.py: closing_facts --> plan.json "closing" --> plan_page.py: closing_block --> PLAN.html (state ref)
                                                                                     plan_public.py stage: the same file --> plan/index.html
```

## Shape

- `closing_facts(repo, ref, path, roster, at) -> dict`, called once in `replan.py` `main` after `check_plan`, before the write (`replan.py:4929`). `roster` is the one `load_roster` read
  (through `show_roster`, `:230`). The state 72 h back is `show_roster` at the newest first-parent commit of the path that is at least 72 h old.
- `closing_block(plan["closing"]) -> str` in `plan_page.py`, the only text, drawn right after the header (`hero`, called at `:1578`). `plan_public.py:74-89` is unchanged: it copies the page.
- **Shown, always**: open batches by name with their stage; the longest chain of open `after` edges; the last 72 h (open then, open now, came in, finished, moved out of the round); unmarked carries, on closed
  batches and on batches that read `carries-open`; open batches with no `resume.checked`; the roster's commit, its age and when it was read; "No closing date is given." A fact that cannot be read says "not known"
  and stops no other. An open batch is one that is neither finished, nor discharged (`roster_lib.discharged`), nor after the closing stamp.
- `resume.checked` is a new word in `RESUME_FIELDS` (`roster_edit.py:284`), no more: it is counted, never expired, never cleared. Until seats write it the line reads "N of N".
- **A date stated by hand** is stored in the roster's top-level key `closing_estimate` `{by, at, facts, text}`: a role with a file in `dev/governance/roles/`, the time, the roster commit it was made on, the words.
  `roster_edit.py set-estimate` writes and clears it, refusing any other `by` and any text `ref_privacy` flags; the page prints it with the word estimate, and no program reads it for anything else.

**Removed against version 2**: range, D1, D2, 1.65, every refusal, repair rate, the 3 h, merges per batch, `because`, `CLOSING_RULES`, `CLOSING_REVIEWED`, `closure_audit`, the check's expiry, and the change to
decision 0018. `closure_slip` keeps its source, `summary.closure`. The range stays as version 2's `one_date.py`, moved to `dev/audit/harnesses/`, imported by no tool, and is scored at the tags of v12.0.0 and v13.0.0
under the roster reading then in use.

## Every place that prints a closing date today

Found by `git grep` and by searching a page drawn from round 12's newest roster for the date itself. New words everywhere: **"the schedule ends"**, and in the header and the
capacity note also what it counts: "the schedule ends <date>: this round's batches as they stand in the roster, the closing stamp and what follows it; not work still to come". With pauses, the same words plus "with" or "without token pauses".

| line | today | becomes |
|---|---|---|
| `plan_page.py:1470-1472` header tile | projected programme close | schedule ends, with what it counts |
| `plan_page.py:1473-1476` tile | close without pauses; paused before close | schedule ends without pauses; paused before the schedule ends |
| `plan_page.py:1382` capacity strip | before the close | before the schedule ends |
| `plan_page.py:1406-1408` capacity | Closure ... with pauses, ... without | the schedule ends ... |
| `plan_page.py:963` line in the issues chart | closure <date> | schedule ends <date> |
| `plan_page.py:1233-1235`, `:1255-1257` next-round pane | planned closure; preliminary closure | where round N's schedule ends; preliminary schedule ends |
| `plan_page.py:1537` with `:3108`, `:3111`; `:1251` with `:1264`: stamp tables, kind `round-close` | Projected (UTC); closes the programme | Scheduled (UTC); the schedule's last stamp |
| `plan_page.py:849-856` stamp line | the version, no date | stays |
| `plan_page.py:1596` slots note | merge batches, closure <date> | merge batches, the schedule ends <date> |
| `plan_page.py:1719` command output | closure <date> | the schedule ends <date> |
| `replan.py:4943`, `:4951` command output | closure <date> | the schedule ends <date> |
| `sweep_gantt.py:143`, `:183`, `:196`; `gantt_drift.py:87`, `:110`; `plan_audit.py:958` seat lines | closure <date> | the schedule ends <date>; the key `CLOSURE` stays, acks name it |
| `plan_phases.py:408`, `:331-347` | would print a `forecast` on phase `closure` | `:139` refuses it there: the hand estimate has one place |

- `round_metrics.py:145` parses the slots note: it must read **both** wordings, since rounds 10 to 12 keep the old one. Its self-test (`round_metrics_selftest.py:159-165`) gains the new form beside the old.
- Tests that pin old words: `plan_page.py:1630`, `:2249`, `:2291`; `sweep_gantt.py:287-298`; `gantt_drift.py:210`. Guide text: `instruments/plan_page.py.md:56`, `instruments/round_metrics.py.md:15`.
- `stamp.py` prints no closing date and does not change. Axis and arithmetic uses (`plan_page.py:557`, `:933`; `replan.py:2049`) stay.

## The public page

- **Refresh**: `plan-beat` (every 1800 s) runs `replan.py` (`beat_jobs.py:470`), then `state_docs.py --push` (`:477`), which draws `PLAN.html` and pushes it. Only when that push moved the state ref does it start
  `pages.yml` (`:491-494`), whose line 100 runs `plan_public.py stage`. A `v*` tag starts the same workflow.
- **Left out**: host paths, account names, session folders and tool attribution (`plan_public.py:66-71` refuses the whole page, so `set-estimate` must refuse them first); a person's name (`by` takes a role only; the words are the writer's to keep free of names);
  the text of carries, notes and `resume.host` (the block prints counts, batch names and stages only).

## Evidence plan

1. Failing test first, `replan.py --self-test`: the first eight cases of `facts.py` on its round-13 roster history (a `done` with no commit, one with a proven commit, one with an unmarked carry, a deferral, a batch after the stamp).
2. `plan_page.py --self-test`: that fixture's plan drawn by `render`, then through `plan_public.stage`; the block is byte-identical in both files. On the same page with the block and the words "schedule ends <date>" cut out,
   the schedule's end and the closing stamp's time appear only in table cells and bar titles, and no `clos(e|es|ing|ure)` stands within 80 characters of a date, before or after. Null control: today's page fails this.
3. Null control: `plan.json` without the key `closing` is byte-identical before and after; `closure_slip` over round 11's cached pages does not move.
4. Mutation: the seven in `facts.py --mutants`, all refused, plus one that restores a word of the table. No golden moves, no claim file, no D12 setup.

**Alternatives.** The facts computed in `plan_page.py`: refused, `plan.json` would then not hold what the page says. **Cost.** One more `show_roster` per beat: 2.4 s on round 12's
roster read as a round-13 one (156 `done`). **Hot files, order**: `replan.py`, `plan_page.py`, `round_metrics.py`, `roster_edit.py`, the two gantt tools, `plan_audit.py`, `plan_phases.py`; one part, after derived-done, alone in its lane.
