# verify-D5-5

Votes: {'weaken': 2, 'verify': 38, 'refute': 1}. Units: finder 91, mine 86. All severities low.

Machine: 4 CPU Linux container. Commands: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D5-5/indep.py` from the tree's root; logs v1_plain.log, v1_pert.log, v1_hi.log, seam_only.log, indep.log.

## Limits that bear on every finding

- The finder's `--perturb` removes the quoted text and then asks whether the text is there. It moves in the stated direction, so no finding is void by the contract, but it proves nothing about the code.
- Most of the finder's predicates look for a source string; they have no null control.
- Evidence passages were gathered by read-only helper agents; every judgement and measurement is the seat's.
- Of my own checks, some execute the code and others read its syntax tree or text. For #7bfe6e790a, #1901cfe3c6, #5760c14897, #6ac97ca85b, #89851b6ad8, #bf0aeda515, #25feab4313, #ff121620ef, #ba56e7a7ba, #fe7af16723 the deciding code was read, not run. indep.py's check of #89851b6ad8 is a placeholder: that vote rests on reading `s2` (returns 1 on a failed fetch) and `scan` (returns that rc, and a later run starts a new pass).

## Ledger sample (30 `true` rows of D5/s5/LEDGER.tsv, seed 13)

Miss rate: 2 of 30 (6.7 %). The ledger holds 3695 true, 435 no-claim, 91 false, 51 unverifiable rows. Rows and code: sample.txt; executed checks: sample_checks.log.

Leads, not findings:

- `tools/audit/seat/owed_watch.py#a383b87d23` (line 59): the stamp is 'led by nothing, `FIRED ` or `- FIRED `'; FIRED_STAMP also matches `- 2026-01-01T10:00Z`.
- `tools/audit/seat/ci_priority.py#4afe1502ad` (line 57): 'SettingError naming the key that refused it'; a setting that is no object raises 'setting is not an object', which names no key.

All 30 rows drawn (rows 2 and 7 are the two above):

- 1 tools/audit/seat/bus.sh#ed50c8fe6f line 2893
- 2 tools/audit/seat/ci_priority.py#4afe1502ad line 57
- 3 tools/audit/seat/merge_train.py#f01f934614 line 6760
- 4 tools/audit/seat/merge_train.py#1621faabfd line 6715
- 5 tools/audit/seat/open_pr.sh#3cf242c0d9 line 47
- 6 tools/audit/seat/orchestrator_tick.py#c468fc35dd line 3367
- 7 tools/audit/seat/owed_watch.py#a383b87d23 line 59
- 8 tools/audit/seat/body_patch.sh#086e9e569d line 394
- 9 tools/audit/seat/merge_train.py#32c7940e09 line 3717
- 10 tools/audit/seat/bus.sh#d9973b8860 line 1377
- 11 tools/audit/seat/merge_train.py#96ac61fd2f line 5159
- 12 tools/audit/seat/beat_jobs.py#5d94036dcc line 775
- 13 tools/audit/seat/orchestrator_tick.py#92925e9c4c line 5862
- 14 tools/audit/seat/bus.sh#b0f3049c76 line 1118
- 15 tools/audit/seat/merge_train.py#16617b0485 line 1923
- 16 tools/audit/seat/merge_train.py#a73f7eb14c line 12275
- 17 tools/audit/seat/body_patch.sh#686a5f3579 line 519
- 18 tools/audit/seat/batch_build.py#892f5ba708 line 312
- 19 dev/audit/harnesses/boost_press_tail_walk.py#8bd2c6db17 line 139
- 20 tools/audit/seat/ledger.py#0018bc2ec5 line 1505
- 21 tools/audit/seat/orchestrator_tick.py#48bfe619a5 line 2882
- 22 tools/audit/seat/bus.sh#cf4e1187d7 line 606
- 23 tools/audit/seat/merge_train.py#5557f57ac4 line 13057
- 24 tools/audit/seat/ci_probe.py#dfba1f337d line 152
- 25 custom_components/heatpump_optimizer/room_source.py#845f9da519 line 318
- 26 tools/audit/seat/corpus_mirror.py#fb2b7a2da7 line 1022
- 27 tools/audit/seat/bare_array.py#1c99e72dd1 line 160
- 28 tools/audit/seat/orchestrator_tick.py#a11f2d90ec line 1333
- 29 tools/audit/seat/merge_train.py#fc2e2b040f line 6721
- 30 tools/audit/seat/merge_train.py#2170cca571 line 4802

## Findings

### D5-s5-01 -- weaken, low

- number: 25 of 28 (load1 1.09, thread_factor 1.00); reproduced 28 (finder's value 28, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/merge_train.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #a4cb2b2f3d contradicted: jobs needing gate: ['sweep-self'] | #9ba4a78a6c contradicted: 9 other files: ['tools/audit/seat/replay_draws.py', 'dev/audit/rca/inherited_red.py', 'dev/audit/harnesses/r10_rca_gate_busy_defer_2.py', 'dev/audit/harnesses/ci3885_light.py', 'dev/audit/harnesses/r10_gate_busy_defer_3.py', 'dev/audit/harnesses/r10_seat_selft | #fd3e3df7d9 contradicted: older failure unstamped -> False; all stamped -> True | #b25616ea05 contradicted: bot tip without runs -> subj, with an approved run -> None | #b498d526ed contradicted: [['git', 'fetch', '-q', 'origin', 'b']] | #4406be31dc contradicted: kind bug -> False | #b0034fe334 contradicted: one of two proofs unread -> [1] | #ec1208307b contradicted: 6 raises; returns ['return None', "return g.mandate_state(cid, comment, thread, now, at, 'merge', g.MANDATE_COVERS_POLICY, 'policy merging')", 'return read[cid]', 'return live'] | #4f55010e8f contradicted: newest review has another body -> carry | #78048f2fc1 contradicted: only _mandate_read | #9037d66214 contradicted: every context green, review settling -> wait=True | #25feab4313 contradicted: a wait gives its attempt back; polls bounds it | #7e2000a3d2 contradicted: future hold -> -30673368846, and the docstring's next sentence says so too (self-contradiction) | #4a66d9008f holds: ran ['worktrees', 'hold', 'resume']: both named steps run, in that order, second stop ignored; the third (pause_resume) is unnamed: an omission, not a false statement | #eb967b39eb contradicted: route can hold 'bot-head', unknown to merge_fastpath | #3f116ef484 contradicted: two failing scripts, #1 in one closure only -> culprit 1 | #ff121620ef contradicted: a third check reads base and head; the key holds neither | #5cadda6761 contradicted: both parse one line: ('merge', 'aaaaaaaaaaaaaaaaaaa / ('merge', 'aaaaaaaaaaaaaaaaaaa | #ad0447e385 contradicted: defs: ['_outside_gate', '_outside', 'outside_is_mains', 'outside_contract', 'real_outside'] | #a1365eaab5 contradicted: no such attribute | #5cfeab0815 contradicted: two priority entries: with blast keys [2, 1], without [1, 2] | #ba56e7a7ba contradicted: one append per batch drain_batches returns | #e5d6893505 contradicted: rules returned ['base', 'budget-raise', 'carry', 'open', 'policy', 'readiness', 'row', 'shape', 'verdict']; undocumented ['readiness'] | #840a7a40ed holds: drained [4, 1]: the three ranks it names hold for the entries its checks use; the later P420 comment 13 lines down adds outside/front: an omission | #fe7af16723 contradicted: a carry PARK gets class PREFLIGHT_PARK | #ee6dacc619 holds: 502 branch guarded by ["f'commits/{x}/check-runs?check_name=' in a"]: None makes that push's check-runs LISTING answer HTTP 502, which is an unreadable listing (of check runs); the sentence speaks of 'the SELFTESTS runs at each of main's pushes', so it holds | #9ee5f796b0 contradicted: files=0 | #73b8f806f2 contradicted: calls readiness_facts=True, readiness=False
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Three of the 28 do not stand. #ee6dacc619: None does make that push's check-runs listing answer HTTP 502, so 'None an unreadable listing' holds. #4a66d9008f: both steps the sentence names run, in that order; the unnamed third (pause_resume) is an omission. #840a7a40ed: the ranks it names hold for the entries its checks use, and the P420 comment 13 lines down adds the rest. Weak but standing: #7e2000a3d2 (the next sentence of the same docstring states the truth), #b498d526ed (only a remote-tracking ref moves). The ones a developer could act on wrongly: #3f116ef484 (culprit: ONE closure suffices, executed), #ff121620ef (cache key omits the undefined-name check's inputs), #4f55010e8f (any approval passes, not the newest, executed), #ec1208307b (raises, not None). Same fault as D5-s5-36 in #9ba4a78a6c ('the one reader' of job logs). Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 24 of 25, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 28 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-02 -- verify, low

- number: 6 of 6 (load1 1.09, thread_factor 1.00); reproduced 6 (finder's value 6, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/orchestrator_tick.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9d634c83e7 contradicted: ('refs/heads/dispatch/fixer-*', 'refs/heads/handoff/*', 'refs/heads/handoff-wip/*', 'refs/heads/handoff-body/*', 'refs/heads/fix/*') | #ed0300baa2 contradicted: constant returns=['(no predecessor)', '(age unknown)'] | #1d97026087 contradicted: repair word rewritten for held batch topics | #2429bc9aed contradicted: 3 ls-remote calls | #dd411a6814 contradicted: slice [:50] | #fd91ec9c86 contradicted: gate \bmandate(?: comment)?:? #?(\d{6,})\b|issuecomment-(\d{6,})\b / tick \bmandate(?: comment)?:?\s*#?(\d{6,})
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 5 of 6, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 6 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-03 -- verify, low

- number: 5 of 5 (load1 1.09, thread_factor 1.00); reproduced 5 (finder's value 5, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/corpus_mirror.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9030ef040c contradicted: exit 2 | #89851b6ad8 contradicted: scan returns: return 0 | return rc | #332aa3b5c3 contradicted: cap read in ['asset', 's4'] | #67f3bda79c contradicted: ANSWERED=('ok', 'gone'), answered('refused: y')=True | #2df97d4943 contradicted: `except Exception` catches MemoryError
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 4 of 5, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 5 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-04 -- verify, low

- number: 3 of 3 (load1 1.09, thread_factor 1.00); reproduced 3 (finder's value 3, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/closeout.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #1ebab90c7d contradicted: flags=['--repo', '--remote', '--main', '--checkout', '--roster-file', '--seats-root', '--orch-root', '--keep-orch', '--report-dir', '--issues-file', '--successor', '--verdicts-drained', '--apply', '--self-test'] | #b5d662fcff contradicted: every git read failed rc 128 -> {'heads': [], 'heads_by_family': {}, 'archive_tags': 0, 'worktrees': 0, 'local_branches': [], 'open_issues': None, 'open_prs': None} | #d15fad48f7 contradicted: keys=[['kept', 'removed', 'gc', 'problems']]
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 2 of 3, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 3 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-05 -- verify, low

- number: 3 of 3 (load1 1.09, thread_factor 1.00); reproduced 3 (finder's value 3, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/cloud_relay.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #5760c14897 contradicted: recorded only when body_only_owed is false; the comment 2 lines below states the exception | #6ac97ca85b contradicted: no worktree read; the function's own later comment says the registry alone holds a review | #1901cfe3c6 contradicted: a second keep has a parent
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. #5760c14897 is the weakest: the comment two lines below it states the exception. #6ac97ca85b is contradicted by a comment inside the same function as well as by the code. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 2 of 3, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 3 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-06 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only custom_components/heatpump_optimizer/runs.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #b04afbe40d contradicted: fine=5.0 at prices 0.1,-0.5; dearest would give 1.0; equal when no price is negative | #37ecbd9289 contradicted: cost beside an out-of-bounds cell=[0.0, 480.0]
- attacks: Household: nothing goes wrong; the file ships but the units are comments. Developer: a reader is told something the code does not do. Production file, comment only: no house behaves differently. #b04afbe40d is false only when some price is negative and larger in size than the dearest (5.0 against 1.0 at prices 0.1/-0.5); with no negative price the sentence is exact. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: yes as source text: the module is imported in real Home Assistant, but a comment has no runtime effect; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-07 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/archscore_layering_seam_census.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9fd7cfc015 contradicted: 12 of 36 keys are read_* | #bf0aeda515 contradicted: snippet's unconditional last return is the guard spelling, so a new slot is planted as a guard
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-08 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/beat_jobs_selftest.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #c0ba364f9a contradicted: real subprocess calls at [942, 945] | #408eccde1e contradicted: gantt runs git 3 times
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-09 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/beatd.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #1ef1aa0788 contradicted: the returned env carries PATH, which a caller then reads back (beatd.py:1123) | #e9438e44df contradicted: 2 of 12 CASES without a null key: ['case6_beat', 'case7_cli']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. #1ef1aa0788 can be read as 'Beat.env's PATH is not reproduced'; the returned dict still carries PATH, and a caller reads it back. #e9438e44df: 2 of 12 CASES have no null control. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-10 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/body_push.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #1f89f53c5b contradicted: ['  git fetch -q origin "refs/heads/$REF" || { echo "body_push: could not fetch $REF" >&2; exit 1; }'] | #c5f6ee8df5 contradicted: refuse exit codes=['1', '4']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-11 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/cloud_dispatch.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #7bfe6e790a contradicted: render's reviewer arm passes a well-formed topic with no pr | #ca35740f96 contradicted: 4 commits, 2 seat-refused -> count 2
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-12 -- weaken, low

- number: 1 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/finder_overlap.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #64a98be34a holds: owner_only=['D1']; 'the one declaration' is scopes.json's key, and paired_dims reads that same key (True) | #09f308791f contradicted: '--prior-estimate' literal appears 1x (its add_argument)
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. One of the two does not stand. #64a98be34a says scopes.json's owner_only is the one declaration every caller reads; paired_dims reads that same declaration (it only skips the helper), so nothing is contradicted. #09f308791f stands: the flag's literal appears once, in add_argument. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-13 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/hooks_setup.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9b9c63e257 contradicted: ('SessionStart', 'PostCompact', 'UserPromptSubmit') | #9989033c93 contradicted: shapes absent from the stub: ['UNREADABLE', 'late']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-14 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/ledger.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9fc895d7fc contradicted: arms: ['REVIEW OWED:', 'RECORD-OWED:', 'DISPATCH:', 'OWNER FLAG:', 'MERGE-READY:', 'BLOCKED-UNFIXED:', 'APPROVAL-OWED:', 'UNLEVELLED:', 'REVIEW STALLED:'] | #bbca103501 contradicted: {'draft-clean': ['MERGE-READY: #7 '], 'unsettled-clean': ['MERGE-READY: #7 '], 'null draft-blocked': [], 'null behind': []}
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. #bbca103501 executed: a draft and an unsettled pull request, merge state CLEAN, both print MERGE-READY; the BLOCKED and BEHIND controls print none. Whether GitHub reports CLEAN for a draft was not measured. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-15 -- verify, low

- number: 2 of 2 (load1 1.09, thread_factor 1.00); reproduced 2 (finder's value 2, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/loop_ledger.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #55c706560a contradicted: 3 groups carry a cm_kind, 2 families | #0f3346df15 contradicted: 3 commits
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. #55c706560a is the weaker: 'two countermeasures' has no marked referent, but no reading gives two of cm_kind (3 groups). #0f3346df15 is plain: 3 commits. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: dropping any one unit leaves 1 of 2, no unit carries the finding. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 2 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-16 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/ancestry_tip_runs.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #786f91d355 contradicted: branch walk does not depend on SHAs given: --merges", type=int, default=25)
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-17 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/boost_freeze_fold_walk.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #0471d8242c contradicted: coordinator lacks the symbol; run rc in v1_hi.log
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. The harness cannot load (rc 1, AttributeError); putting the symbol back loads it. It is a committed record nothing in the gate runs, so the cost is to whoever re-runs it. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate; harness_imports.py --perturb (symbol restored) is a real one: load failures 1 -> 0. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: N-move-stale-path (an executable consumer resolves a symbol at its old home); nearest existing I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-18 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/ceiling_probe.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #ccc0c41d23 contradicted: 1 of 4 arms can print absent
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-19 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/ci-version-edit/pr_contract_shapes.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #9bf6da3c7a contradicted: governance.yml jobs=['policy-docs', 'instrument-self-tests', 'env-matrix', 'wave-script', 'record']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-20 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/ci3885_light.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #bb51224e64 contradicted: printed literals: ['); job listings unread ']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-21 -- refute, low

- number: 0 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/ci3885_queue.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #d924196e5f holds: one job first started 10 min AFTER the newer head, 15 min long -> {'runs': 1, 'runner_min_after_newer_head': 15, 'jobs_started_after_newer_head': 1}: its minutes ARE counted, as the whole sentence ('never started before that moment') says
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. REFUTE. The finder cut the sentence: it reads 'minutes of jobs that never started BEFORE THAT MOMENT (queue slots a cancel frees)'. Executed on a planted run whose one job started 10 min after the newer head and ran 15 min: runner_min_after_newer_head = 15, so those minutes are counted, as the sentence says. The separate job count is an additional output, not a contradiction. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: none: the sentence holds (I5 had it been false); seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-22 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/closing_keyword_ownership.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #5281f0202c contradicted: REVIEWER has 13; the comment's own split is 11+2=13
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-23 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/codescan_1217_regex.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #d9719386e1 contradicted: longest tail at the #78 corpus=4 tokens
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-24 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only dev/audit/harnesses/cop_dither_fabric.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #c544fd54e5 contradicted: annotated float | None, string returns=[]
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-25 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/agy_cloud_admin_merge.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #481d50d927 contradicted: the finally is conditional and writes the value read before; it is 'active' whenever the rule was active
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. When the rule was active, which is the ordinary case, 'active' is what is written back. The sentence is false when it was disabled or in evaluate mode. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-26 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/agy_cloud_dispatch.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #02a14b525b contradicted: ROLES=('fixer', 'reviewer', 'designer', 'design-reviewer', 'ci-runner'); fire synopsis: fire --role fixer|reviewer|designer|design-reviewer
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. A usage synopsis that omits one accepted role; the enqueue line of the same docstring lists it. An incomplete list, low even among these. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-27 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/agy_sync_from_claude.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #c9cccc5f49 contradicted: compares on the stored record: ["prev.get('sources_sha256') == cur_digest"]
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-28 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/beat_jobs.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #e22227c2cb contradicted: written under S/beatd: ['pulse.txt', 'scorecard.txt', 'toolchain.txt']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-29 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/bottleneck_check.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #e730069647 contradicted: functions planted: ['judge', 'remembered', 'state_of', 'worse']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-30 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/churn_guard.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #13ad757512 contradicted: act called with {3} arguments
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-31 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/ci_pause.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #6e695a93d4 contradicted: roster_lib runs its own git: def git_in(repo: str): """A `git(argv) -> (returncode, output)` runner in `repo`, the shape `default_roster_ref` takes so a caller with its 
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-32 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/ci_predict_replay.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #d14ad1e379 contradicted: 5 columns printed, 4 documented
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-33 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/ci_probe.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #2be206fcc5 contradicted: '-F' argv literals=0
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-34 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/content_guard.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #6c50ab0f3e contradicted: a third blob 'new here' is used
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-35 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/delivery_row.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #8d28afa0c6 contradicted: ROW_DIR uses in bus.sh: ['ROW_DIR=dev/programme/delivery', 'mkdir -p "$W/seat/$ROW_DIR"', 'printf -- \'- [#%s](https://github.com/o/r/pull/%s) — **open**\\n\' "$n" "$n" > "$W/seat/$ROW', 'git -C "$W/seat" checkout -q --detach "$h1"; printf \'edited\\n\' >> "$W
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. The sentence names a refusal that was retired: a seat would write a row nobody requires. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-36 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/failure_logs.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #bf5ee10584 contradicted: replay_draws.py reads at [288, 131]
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. The script's own reads do go through the one reader; the sentence is false of the tree (replay_draws.py reads the endpoint itself). Same fault as D5-s5-01's #9ba4a78a6c. Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-37 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/gh_read.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #df6848354f contradicted: the rule stands in instruments/gh_read.py.md
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-38 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/handoff_push.sh, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #e481010eaf contradicted: regex takes 'Resolves #12'
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-39 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/handover_prompt.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #666735d150 contradicted: also left out: ['absorbed', 'refused', 'deferred']
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-40 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/hooks/git_identity.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #c408a0dd60 contradicted: the line is appended inside a loop over 2 keys
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true

### D5-s5-41 -- verify, low

- number: 1 of 1 (load1 1.09, thread_factor 1.00); reproduced 1 (finder's value 1, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)
- method: V1: claims.py --only tools/audit/seat/owed_watch.py, --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: #87135fe74e contradicted: offsets from the one 60-min stamp: ['+ 120', '+ 300', '+ 60', '+ 90', '- 60'] s
- attacks: Household: nothing goes wrong; the file is a developer tool or audit harness that Home Assistant never loads. Developer: a reader is told something the code does not do. Read whole with its neighbours, no wording makes the sentence true.  Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate. Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: one unit, nothing to drop. Counts are contention-immune.
- reachable: not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved
- class: I5; seam rule enumerates: no: it prints the 1 hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear
- metric: comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub); finder's: units whose quoted fragment stands in the unit and whose predicate is true
