# D5-s6, round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: the seven files of this seat that changed since the intake baseline. Every comment and docstring unit in them was checked.

## Result

- 578 units: 493 true, 53 false, 32 with no claim, 0 unchecked.
- Two defects stand apart from the wording: the merge driver refuses the committed bug-class register (D5-s6-01), and the plan page prints a section order it does not have (D5-s6-02).
- 9 findings: 1 medium, 8 low.

## Method

Each unit has one check in `checks/` that calls or parses the production code and fails when the code contradicts the text. `run_ledger.py` runs them all and writes `ledger.tsv` (verdicts) and `detail.tsv` (criteria flags). Where a literal probe failed but the text holds for a competent reader, `adjudication.py` records the ground and the unit counts as true. C5 counts sentences over 40 words; a list item, table row or command line ends a sentence. C3 and C4 were judged by reading.

`perturb.py` makes one small code edit per file in a temporary copy. The unit id stays the same, so only the code moves the count. Correcting a unit's text instead gives it a new id: it leaves the false count and shows as unchecked until it has a check.

## Counts per file

| file | units | false | C3 | C5 | false after the edit | units the edit turned true |
|---|---|---|---|---|---|---|
| `tools/audit/carry_audit.py` | 152 | 11 | 2 | 10 | 10 | 1d052ca7fa |
| `tools/audit/check_scopes.py` | 63 | 5 | 0 | 10 | 4 | 1c04124e84 |
| `tools/audit/seat/plan_page.py` | 104 | 8 | 0 | 3 | 7 | 563b8f77fe |
| `tools/audit/seat/plan_phases.py` | 26 | 4 | 0 | 3 | 3 | efe602284c |
| `tools/audit/seat/roster_lib.py` | 146 | 17 | 6 | 19 | 16 | c04baabbe4 |
| `tools/ci/shards.py` | 23 | 2 | 0 | 1 | 1 | 2e820ab477 |
| `tools/merge/ledger_merge.py` | 64 | 6 | 4 | 2 | 5 | bd0b2a4c23 |

## Findings

### D5-s6-01 (medium, bug): The ledger merge driver refuses the committed bug-class register it says it merges

When two branches each append an _rca entry to the committed dev/audit/config/bugclasses.json, the merge driver exits 1 and leaves conflict markers, while its module docstring says the _rca table merges entry by entry.

_format accepts a file only if json.dumps(...) plus a final newline equals its bytes. The committed register ends in `}` with no newline, because its writer, tools/audit/fold_ledger.py lines 203 and 516, writes json.dumps output alone. merge_text therefore raises Refuse before merge3 runs, and git's text merge leaves the conflict the driver exists to remove. The self-test builds its own register text with a newline, so it passes. The eight latest commits that touch the register all lack the newline.

- Measured: 1 ledgers refused, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/register_merge.py`
- Perturbation: End the register text with a newline (register_merge.py --newline); observed 0
- Fix scope: Make the writer and the driver agree on the final newline, and have the self-test check that every committed routed JSON ledger round-trips through _format.

### D5-s6-02 (low, bug): The plan page and its source place the round phases above the group lanes; they are drawn below

Six texts, one of them printed on the page ("The fix waves are the group lanes below"), state a section order that render() contradicts.

The page template puts {{phases}} after the Swimlanes section and the status strip. Two arms of plan_page.py --self-test pin that order, and fail when the placeholder moves up, so the order is intended and the texts are wrong.

- Measured: 6 texts contradicted, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/page_order.py`
- Perturbation: Move {{phases}} above the Swimlanes section in _TEMPLATE (page_order.py --move); observed 1
- Fix scope: Correct the sentence plan_phases.section prints and the five comment texts; the drawn order is pinned by the self-test.

### D5-s6-03 (low, hygiene): carry_audit.py: 11 of 152 comment units are false of the code they sit on

11 of the 152 comment and docstring units of tools/audit/carry_audit.py fail criterion C1 or C2 under an executed check of the code: sweep_ref "never main's copy" returns origin/main when the round ref is absent; NOTE_HEADING "makes every item under it a note" is not consulted in a blocked verdict; the `# a fence, as tests/doc_claims.py reads one` line also toggles on ~~~, which that file does not read. Also 10 units fail C5 (a sentence over 40 words) and 2 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): 46bb5aa976 2, e6dffe932c 875, fe54ae8ab3 883, 855918eb49 914, 2565f8c976 972, 1d052ca7fa 115, b688360ed6 152, 563c4d46d2 160, 9aba63ea19 222, c9967539d2 1554, 2818f5cf00 1938. ledger.tsv gives what the code does for each.

- Measured: 11 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/audit/carry_audit.py`
- Perturbation: FRICTION_OPENS admits `*` in an id (perturb.py --file tools/audit/carry_audit.py); observed 10
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-04 (low, hygiene): check_scopes.py: 5 of 63 comment units are false of the code they sit on

5 of the 63 comment and docstring units of tools/audit/check_scopes.py fail criterion C1 or C2 under an executed check of the code: the docstring and two self-test comments say each perturbed tree is refused by the path it names, but several arms test only the return value; the `rest` comment omits that mode `files` ignores steps. Also 10 units fail C5 (a sentence over 40 words) and 0 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): 3b18835e26 2, 1c04124e84 102, e70c8acb23 778, d92e572d88 1167, 4212e119ac 1218. ledger.tsv gives what the code does for each.

- Measured: 5 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/audit/check_scopes.py`
- Perturbation: resolver: drop the `d["mode"] == "files" or` clause (perturb.py --file tools/audit/check_scopes.py); observed 4
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-05 (low, hygiene): plan_page.py: 8 of 104 comment units are false of the code they sit on

8 of the 104 comment and docstring units of tools/audit/seat/plan_page.py fail criterion C1 or C2 under an executed check of the code: fetch_github is called the only network edge while main() runs git fetch; the closed predicate also covers refused and deferred; bottleneck_check is called the one owner of thresholds this file types again as 0.6, 0.7 and 2 h. Also 3 units fail C5 (a sentence over 40 words) and 0 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): 8f745459c1 2, 8a2d59a551 121, 270364f06b 564, bb22dbaf92 1010, 563b8f77fe 84, 2d99575227 215, a96f497f5e 320, 19f6fb8e9f 1443. ledger.tsv gives what the code does for each.

- Measured: 8 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/audit/seat/plan_page.py`
- Perturbation: flow_section: read the three alert thresholds from bottleneck_check.THRESHOLDS (perturb.py --file tools/audit/seat/plan_page.py); observed 7
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-06 (low, hygiene): plan_phases.py: 4 of 26 comment units are false of the code they sit on

4 of the 26 comment and docstring units of tools/audit/seat/plan_phases.py fail criterion C1 or C2 under an executed check of the code: timeline says a phase reaching past either end of the axis says so, but a bar cut at the right end prints nothing; the docstring says waiting_on is present only with status waiting, and violations accepts it on a done phase. Also 3 units fail C5 (a sentence over 40 words) and 0 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): 78de88b88a 2, bdf1e4a9c2 259, 3ee8e0474e 385, efe602284c 517. ledger.tsv gives what the code does for each.

- Measured: 4 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/audit/seat/plan_phases.py`
- Perturbation: timeline: print "until <date>" on a bar cut at the right end (perturb.py --file tools/audit/seat/plan_phases.py); observed 3
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-07 (low, hygiene): roster_lib.py: 17 of 146 comment units are false of the code they sit on

17 of the 146 comment and docstring units of tools/audit/seat/roster_lib.py fail criterion C1 or C2 under an executed check of the code: the module docstring and the DONE_STAGES comment define open by DONE_STAGES while is_open reads CLOSED_STAGES; default_roster_ref says no reader silently reads a stale roster while four callers drop its note; depth_of says open groups only and returns every group. Also 19 units fail C5 (a sentence over 40 words) and 6 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): d0dce9e6e5 2, 0facecb634 370, 8a7fa084fc 682, 7756c72b99 815, dbd6efeb0d 919, 37291225d2 947, c04baabbe4 1091, 6c069534e3 1186, 927bf2ab5f 34, 13181cf03a 82, c41d3a75cb 86, b20c9d83c4 104, e41163b70f 106, 3afef1dd4e 114, f6e8a986a9 672, 14b7b04875 1001, 86c0a324b6 1436. ledger.tsv gives what the code does for each.

- Measured: 17 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/audit/seat/roster_lib.py`
- Perturbation: rca_subjects: rstrip instead of strip (perturb.py --file tools/audit/seat/roster_lib.py); observed 16
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-08 (low, hygiene): shards.py: 2 of 23 comment units are false of the code they sit on

2 of the 23 comment and docstring units of tools/ci/shards.py fail criterion C1 or C2 under an executed check of the code: the docstring gives the shard count as a clamped ceiling, but one heavy script gives 2 where the formula gives 4; tools/plan/durations.json is listed as self-test data while replan.py reads it. Also 1 units fail C5 (a sentence over 40 words) and 0 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): 38db400953 2, 2e820ab477 76. ledger.tsv gives what the code does for each.

- Measured: 2 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/ci/shards.py`
- Perturbation: READERS: class tools/plan/durations.json generic (perturb.py --file tools/ci/shards.py); observed 1
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

### D5-s6-09 (low, hygiene): ledger_merge.py: 6 of 64 comment units are false of the code they sit on

6 of the 64 comment and docstring units of tools/merge/ledger_merge.py fail criterion C1 or C2 under an executed check of the code: replay says a first parent's .gitattributes routes no ledger, which stopped holding once the routing merged, so its "without the driver" column runs the driver; the cap comment says no gate compares a cap with its base while budget_raise_gate.py does. Also 2 units fail C5 (a sentence over 40 words) and 4 fail C3 (restatement).

Each text states something the code beside it does not do. Units (id, line): a27df1efa0 2, 9c634c81ba 1012, 265549d31e 339, bd0b2a4c23 670, 8ab5bea752 804, 821e933eb7 1028. ledger.tsv gives what the code does for each.

- Measured: 6 false units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py --file tools/merge/ledger_merge.py`
- Perturbation: self-test fixture: give one side a different dead_methods (perturb.py --file tools/merge/ledger_merge.py); observed 5
- Fix scope: Correct or delete each listed unit; change the code instead where the text states the intended behaviour. Split the sentences over 40 words.

D5-s6-02 and the per-file findings overlap on four units (`8f745459c1`, `270364f06b`, `bb22dbaf92` in plan_page.py, `78de88b88a` in plan_phases.py) and in part on `bdf1e4a9c2`.

## False units

| unit | line | what the code does |
|---|---|---|
| `tools/audit/carry_audit.py#46bb5aa976` | 2 | HTML comments are not dropped (only a line opening with <!--); a body item elsewhere is also a finding via owed_carry; the round-branch fallback applies with --roster-ref too; `dismissed:` words need 2+ characters; a supersede exempts a destination; drift misses a brief the later roster lacks; `rost |
| `tools/audit/carry_audit.py#e6dffe932c` | 875 | with the round branch absent in the clone, roster_lib.reader_ref answers origin/main, main's copy (roster_lib.default_roster_ref) |
| `tools/audit/carry_audit.py#fe54ae8ab3` | 883 | a group (or brief key) absent from the later ref reports no lost brief: the brief test needs other.get('brief') is not None |
| `tools/audit/carry_audit.py#855918eb49` | 914 | prepr.sh's carry_line fixture copies carry_audit.py with roster_lib.py and topic_grammar.py (tools/pr/prepr.sh:4262) |
| `tools/audit/carry_audit.py#2565f8c976` | 972 | no own.py exists anywhere in the tree |
| `tools/audit/carry_audit.py#1d052ca7fa` | 115 | frictionEntries also opens on `*<id>:` (e.g. `*.py: unclear: x`); FRICTION_OPENS does not, so such a line folds into the item above |
| `tools/audit/carry_audit.py#b688360ed6` | 152 | NONBLOCK is not read in `## Evidence` or in a merge verdict's non-findings sections, and not inside an approval condition or a negated deferral |
| `tools/audit/carry_audit.py#563c4d46d2` | 160 | NOTE_HEADING is not consulted in a blocked verdict, nor in a merge verdict section that does not also open with a findings word |
| `tools/audit/carry_audit.py#9aba63ea19` | 222 | tests/doc_claims.py reads ``` fences only (no ~~~); items() also toggles on ~~~ and on either marker at any indent |
| `tools/audit/carry_audit.py#c9967539d2` | 1554 | a refusal returns None, and run(..., d=None) then raises AttributeError in audit(): the self-test crashes |
| `tools/audit/carry_audit.py#2818f5cf00` | 1938 | there is no not-required-check carve-out: under ## Findings the check's own clause is flagged non-blocking too |
| `tools/audit/check_scopes.py#3b18835e26` | 2 | a name that is only read (no step presents it) stays a level; several --self-test arms (D1/D2, exclude a covered path) assert only the return code, not the path |
| `tools/audit/check_scopes.py#1c04124e84` | 102 | in mode 'files' rest excludes every explicitly named file, whatever the block's steps |
| `tools/audit/check_scopes.py#e70c8acb23` | 778 | main() prints p3_input's merged object (card and group halves, ref, roster_ref); open_cards_report is only its card half |
| `tools/audit/check_scopes.py#d92e572d88` | 1167 | the 'exclude a covered path' arm is `not ok_tc`: it accepts any refusal, naming no path (the dead and unreasoned arms likewise) |
| `tools/audit/check_scopes.py#4212e119ac` | 1218 | the 'static entry naming nothing' and 'static entry with no reason' arms assert only `not r_dead` / `not r_bare`, not the printed name |
| `tools/audit/seat/plan_page.py#8f745459c1` | 2 | carries-open discharged renders done; live comes from plan groups[g].live; phases are drawn below the lanes and only for the plan's round; '-pr' removed anywhere in the tail |
| `tools/audit/seat/plan_page.py#8a2d59a551` | 121 | main() also runs `git fetch -q origin` for an origin/ roster ref |
| `tools/audit/seat/plan_page.py#270364f06b` | 564 | Swimlanes is the first section; the issues chart follows the status strip and phases |
| `tools/audit/seat/plan_page.py#bb22dbaf92` | 1010 | the template places {{phases}} after the swimlanes, waves of the lanes come first: the phases are drawn BELOW the group lanes |
| `tools/audit/seat/plan_page.py#563b8f77fe` | 84 | flow_section types the thresholds 0.6, 0.7 and 2 h as its own literals |
| `tools/audit/seat/plan_page.py#2d99575227` | 215 | not is_open is CLOSED_STAGES: done, rca-done, absorbed, refused, deferred |
| `tools/audit/seat/plan_page.py#a96f497f5e` | 320 | the only rows this clause changes are groups held behind a deferred one |
| `tools/audit/seat/plan_page.py#19f6fb8e9f` | 1443 | no orch-machinery DESIGN.md is in the tree; the harness file and the five defect mutants exist and each fails its arm |
| `tools/audit/seat/plan_phases.py#78de88b88a` | 2 | plan_page draws the phases section below the group lanes, not above; waiting_on is accepted on a phase that is not waiting; an unlisted finders, verify-judge or plan row prints 'duration unmeasured' or the plan model's hours, not a dash; an accepted year-9999 date makes section raise OverflowError;  |
| `tools/audit/seat/plan_phases.py#bdf1e4a9c2` | 259 | the plan page draws the group lanes above the phases, not under them; only a cut at the left of a started bar, or a bar or forecast wholly off the axis at one side, is said; a bar or forecast running past the right end, and a forecast wholly before the start, are clamped with no note |
| `tools/audit/seat/plan_phases.py#3ee8e0474e` | 385 | items are drawn under every phase that is not done (waiting and not-started too), and with an axis only the intro note mentions the group lanes; the fix-waves row is unchanged |
| `tools/audit/seat/plan_phases.py#efe602284c` | 517 | on the plan axis a bar running past the right end is cut with no visible note |
| `tools/audit/seat/roster_lib.py#d0dce9e6e5` | 2 | open means stage not in CLOSED_STAGES: absorbed, refused and deferred are not in DONE_STAGES and are not open |
| `tools/audit/seat/roster_lib.py#0facecb634` | 370 | ci_priority.py, ci_pause.py, outside_intake.py and cancel_superseded.py take the ref with [0] or `ref, _` and drop the note, so they read a stale roster silently |
| `tools/audit/seat/roster_lib.py#8a7fa084fc` | 682 | any other non-blank text is also covered, whether or not the mandate covers it |
| `tools/audit/seat/roster_lib.py#7756c72b99` | 815 | depth_of returns a depth for every group, closed ones included, not only the open groups; gen_table_rev3.py and gen.py's refusal are not in the tree |
| `tools/audit/seat/roster_lib.py#dbd6efeb0d` | 919 | one pass in roster order mixes after-edge groups and file sharers (a file sharer listed earlier precedes a reverse after-edge); excluded stages are all CARRY_CLOSED: done, rca-done, absorbed, refused, deferred |
| `tools/audit/seat/roster_lib.py#37291225d2` | 947 | tools/plan/group_costs.py also reads a roster group's model field (g.get('model') -> fixer/reviewer, lines 234, 381, 478) without group_model |
| `tools/audit/seat/roster_lib.py#c04baabbe4` | 1091 | tokens are stripped of leading dots and dashes too (t.strip('.-')), not trailing only |
| `tools/audit/seat/roster_lib.py#6c069534e3` | 1186 | a gid the roster does not hold ranks RANK_TOP when its normalized id is in `critical`; replan's tiers also have a main tier above hotfix that dispatch_rank lacks (a -MAIN-FIX group is RANK_OTHER) |
| `tools/audit/seat/roster_lib.py#927bf2ab5f` | 34 | roster_sync.derive writes the disposition carries-open from a merged pull request when a carry is pending |
| `tools/audit/seat/roster_lib.py#13181cf03a` | 82 | DONE_STAGES is done and rca-done only; absorbed, refused and deferred are not in it yet close a group (is_open False, gates False for absorbed and refused) |
| `tools/audit/seat/roster_lib.py#c41d3a75cb` | 86 | the after-edge closure (gates) reads RELEASING_STAGES: deferred still gates, refuted does not |
| `tools/audit/seat/roster_lib.py#b20c9d83c4` | 104 | carries-open is a disposition that closing_stage derives: roster_sync writes it on a merge with a pending carry |
| `tools/audit/seat/roster_lib.py#e41163b70f` | 106 | the reconciler records in-progress only; roster_sync.derive never writes fixing |
| `tools/audit/seat/roster_lib.py#3afef1dd4e` | 114 | an unpriced size raises PlanError naming the size, not KeyError; tests/closure.py records replan.py and durations.json in the closure although tools/plan/ is INERT |
| `tools/audit/seat/roster_lib.py#f6e8a986a9` | 672 | gate_kind returns covered for any non-blank text that lacks 'owner decision', whether or not it names a mandate or a covered prefix |
| `tools/audit/seat/roster_lib.py#14b7b04875` | 1001 | a second value is read: source 'user' (roster_edit.py _hotfix_by_why for user-production-bug, and set-field refuses to move source off 'user' under that rule) |
| `tools/audit/seat/roster_lib.py#86c0a324b6` | 1436 | five module views are comprehensions over STAGE_KIND: STAGES, DERIVABLE, LIVE_CLAIM, DONE_STAGES, DISPOSITION |
| `tools/ci/shards.py#38db400953` | 2 | the count is the number of non-empty lanes, which can be below the clamped estimate (one heavy selected script gives n=2, not 4), and the 'every script' estimate omits FAST_SKIPS |
| `tools/ci/shards.py#2e820ab477` | 76 | tools/plan/durations.json is classed fixture but is the live duration model replan reads (its ci['fast (3.14)'] median) |
| `tools/merge/ledger_merge.py#a27df1efa0` | 2 | The committed bug-class register has no trailing newline (its writer, fold_ledger.py, adds none), so merge_text refuses it and two appended _rca entries do not merge; survivor_triage/killed_by/recorded are no longer in the ledgers named (dispositions are one file each under tests/mutation_ledger/, u |
| `tools/merge/ledger_merge.py#9c634c81ba` | 1012 | Counts only the files listed in LEDGERS: a conflict in a routed tests/closures_recorded/ file is not counted. |
| `tools/merge/ledger_merge.py#265549d31e` | 339 | tools/policy/budget_raise_gate.py compares max_survivor_fraction (MAX) between the merge base and the head of every *_budgets.json, so a gate does compare this cap with its base. |
| `tools/merge/ledger_merge.py#bd0b2a4c23` | 670 | Only the counts a side moved differ: in the fixture below dead_methods is 0 on all three sides. Counts both sides moved do take base plus both deltas. |
| `tools/merge/ledger_merge.py#8ab5bea752` | 804 | A line-shift change is also a re-key: a base row whose line key moved (line form to line form) is aligned onto the moved key. |
| `tools/merge/ledger_merge.py#821e933eb7` | 1028 | The first parent of any merge made since the routing landed carries the same ledgermerge lines as this tree, so the 'without' column also runs the driver for it. |

## Non-findings

- 493 of 546 claim units are true of the code beneath them; 25 of those fail a literal probe and hold as read, with the ground for each in adjudication.py: `true=493 false=53 no-claim=32 error=0`, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py`
- No unit fails C4 (history over half): `C4=0 (judged by reading each unit)`, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/run_ledger.py`
- Of 179 path citations, 27 do not resolve in the stripped export. Read one by one, 2 name nothing in the baseline (own.py, orch-machinery DESIGN.md; both counted above). The rest are placeholders, output names, planted names, archived files the text says are archived, or files the strip removed: `paths_cited=179 paths_unresolved=27`, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/structure.py`
- Every flag a module docstring shows for its own command is read by the module; the 3 unread ones belong to other commands the text names (replan.py --out and --check, mutation_table.py --normalize): `usage_flags=49 usage_flags_unread=3`, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/structure.py`

## Not finished

- D5.M1: Handed-over items C1, C202 were not examined: they lie outside the seven files round 12 gives this seat, or name no file.
- D5.M3: Handed-over items C2-C3, C201, C205, C208, C210 were not examined: they lie outside the seven files round 12 gives this seat, or name no file.
- D5.M4: Handed-over items C4-C200, C203-C204, C206-C207, C209, C211 were not examined: they lie outside the seven files round 12 gives this seat, or name no file.
- D5.M4: Issue and pull-request numbers cited in the 578 units were not resolved (the seat reads no GitHub). Equivalence with the archived gen_table_rev3.py, and cited past measurements, were not re-run.

## Leads

- D5-s5: `tools/audit/seat/ci_priority.py`, default_roster_ref call, line 275: drops the staleness note roster_lib says the caller prints; ci_pause.py line 141 and outside_intake.py line 259 do the same
- D5-s10: `tools/pr/cancel_superseded.py`, default_roster_ref call, line 383: drops the staleness note as well
- D5-s10: `tools/plan/group_costs.py`, model reads, lines 234, 381 and 478: reads a group's model field directly, beside roster_lib.group_model, which calls itself the one reader
- D5-s6: `tools/audit/fold_ledger.py`, register writes, lines 203 and 516: writes the bug-class register with no final newline; outside this round's seven files, cause of D5-s6-01

## Harnesses

- `dev/audit/rounds/round12/D5/s6/run_ledger.py`
- `dev/audit/rounds/round12/D5/s6/structure.py`
- `dev/audit/rounds/round12/D5/s6/register_merge.py`
- `dev/audit/rounds/round12/D5/s6/page_order.py`
- `dev/audit/rounds/round12/D5/s6/perturb.py`
- `dev/audit/rounds/round12/D5/s6/adjudication.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_carry_a.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_carry_b.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_ledger.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_page_a.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_page_b.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_phases.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_roster_a.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_roster_b.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_scopes.py`
- `dev/audit/rounds/round12/D5/s6/checks/c_shards.py`

`run_ledger.py` takes about a minute; the others take seconds, except `perturb.py` at about four minutes.

## Exposure

Comments cite earlier finding ids, issue numbers and review rounds; none was followed. One file the export strips, dev/audit/rounds/round9/fixplan/gen.py, was read at the baseline only to confirm that the function a docstring cites exists. The seat prompt listed 211 unfinished items of earlier rounds.
