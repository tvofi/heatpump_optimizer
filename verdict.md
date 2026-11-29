Design review: revise 8b8bc38c6060718f61e9da83b67e41bac024b076 architecture-unsound harness

Group R11-CI-CASE-SELECT-P3 (#3885). I reviewed design.md at 8b8bc38c60 against origin/main b34a7a2386 (still
main's tip at review time) and #3956's head 68b9c9b5cd, each from its own detached worktree. Inputs read: approved
25fa1f763e (verdict b7e7f57f), P2 b8546515c2 section 3, P2 BLOCKED.md at e5449564, #3958 body.

## Re-measured figures

- 14 of 253 and 6 of 66 moved spans: reproduced at both 68b9c9b5 and b34a7a23 (`case_select.split` over
  `git show <ref>:<script>`, compared against #3956's table by span `hash`). Blob moved and header equal for
  features.py and entities.py. Each script has one new span and loses none, and the table holds 252 and 65 spans. At
  `recorded_at` dc73afe7 itself, the table already differs from the text by 7 of 252 and 3 of 66 spans. That
  confirms section 1: the union describes no text. Also seen: tests/features_plan.py has its header moved at both
  refs, so it reads FULL today.
- 7756.5 script-seconds over 36 scripts: reproduced (`tests/closures.json` `recorded`, b34a7a23). 4964 s is
  features.py 2235.0 plus entities.py 2725.0.
- +11.4%: this is #3958's Linux pair at two-job load, 850 s recorded against 763 s plain (850/763 = 1.114).
  features.py is 1135/1063 = +6.8%. I checked the arithmetic and the source but did not re-run it: a Linux recording
  takes hours. #3958's own carry says to re-measure it on a CI runner.
- 45 of 104 first-parent commits in 7 days: reproduced (window ending 2026-11-29T13:11Z).
- "2-15 a day" does not reproduce. See point 6.

## Revise points

1. design.md section 3, bullet W, "Cost: the recording only. A table-only push to main is light", and section 5's
   cost term, which adds FULL "under P" only. This is wrong. `tests/case_closures.json` is in `tests/closure.py`
   `GATE_FILES` (line 534 at both refs). `tools/ci/prelude.py` lines 679-686 grade a light push "as a pull request
   over it would be", scope `auto` over its range, and closure.py's GATE_FILES arm then selects every script. So
   every W landing also costs one FULL run on main, 7756.5 s at b34a7a23. The P2 BLOCKED.md section 5 that the note
   cites says so: "The main-side writer ... removes `dirty` only, never the CI-1 rerun floor". Under P a landing
   costs two runs, the record PR's run plus the train's merge push. Fix wanted: price W at recording + 1 FULL per
   landing and P at recording + 2 FULL (or state the train's batching rule that makes it one). Otherwise, design
   taking the table out of `GATE_FILES` under the one-writer invariant, the lever BLOCKED.md section 5 names,
   with its soundness argument. (architecture-unsound)
2. design.md section 5, the definition of `gain`. Comparing against `fresh` overstates the gain. Under P3 a plan
   never reads a fresh table. It reads one recorded at the last nightly, aged by up to a day of main edits (4-13 a
   day on the busy days, point 6). Fix wanted: `gain = Σ(seconds(aged committed plan) - seconds(plan on a table
   recorded at main@T-24h))`, both planned at T. Also name the factor behind "scaled to per day": the source and
   window for the PR CI runs per day that select features.py or entities.py, measured over the same 7 days as section
   1's edit rate. As written, the stop rule can pass on a gain the design never delivers, and its result cannot be
   reproduced. (harness)
3. design.md section 5, null control. "The census with `fresh` against itself prints identical plans, so `gain = 0`"
   cannot move: a harness that ignores its table argument also prints 0 and passes. Section 5 expects part B to
   fail today on a gain near 0, so that broken harness would decide the outcome without anyone noticing. Fix wanted:
   add a positive control that moves under the perturbation. Take a table equal to `fresh` except that k spans have
   a planted `hash` (or a dropped `files` unit). It must give a gain equal to the seconds of the spans that plan now
   runs, within the census's own seeds. Keep the identity null beside it. (harness)
4. design.md section 2, the invariant "of exactly the blob `origin/main` holds for that script when the entry
   lands", against section 3, bullet P. Under P the entry lands when the train merges `record/case-closures`, hours
   after the job's moved-blob drop. At 45/104 editing commits a week, main has often moved S by then. No P-side
   check is specified, so under P the invariant is false. Fix wanted: specify a check at merge time, for example the
   record PR's CI running `stale` against its base and refusing a moved S, with a mutant. Or restate the invariant
   as "recorded on a text that is an ancestor of main", and show that #3956's aged reading is sound under that
   weaker form. (architecture-unsound)
5. design.md section 6, "Policy, owner approves before merge". Under W the policy list is missing
   `dev/governance/decisions/0011-app-authored-identity.md`. Its "Amendment: the ledger-writer App" fixes hpo-ledger's
   write set as `tests/mutation_ledger/killed_by/` "and nothing else". It also fixes the subject and the commit-set
   check (`drain_push_problems`: exactly one commit on main's tip). W widens all three, and `tests/entities.py`
   line 38972 pins the `ledger` environment's job. Fix wanted: name the 0011 amendment and a commit-set check
   alongside the write-set check, both conditional on W. Under P, section 3 defers "whether a generated table pull
   request needs a fix review" to "the policy edit (section 6)", but section 6 has no such text. Fix wanted: name the
   rule file and the predicate. Record-autofix's automerge guard (nightly.yml lines 605-612) is the precedent.
6. design.md section 1, "Edit rate ... 2-15 a day", reused in section 4 ("up to 15 FULL record PRs a day") and
   section 7. This does not reproduce with the stated command. By committer date in local time the per-day counts
   for 11-22..29 are 3, 1, 0, 13, 11, 6, 6, 5. In UTC they are 4, 0, 0, 13, 12, 5, 6, 5. Fix wanted: "0-13 a
   day", with section 4's ceiling recomputed. 45 of 104 stands.

## Checked and sound

- Seam: `tests/case_select.py` is the table's only writer. `record --union` (line 871), `union_entry` (lines 720,
  1364) and `derive_closures.sh` line 200 are the only union callers. `selftest_table_once.py` and
  `tools/ci/selftest_scope.py` have their own `union_entry`. `merge_tables` stays for `ledgermerge`
  (`.gitattributes` line 33, `ledger_merge.py` lines 103 and 112).
- recorder-rc carry: `record` saves before it returns `rc` (lines 866-875). The carry is real.
- Code-owned classification: `.github/workflows/nightly.yml` (CODEOWNERS line 121), `tests/derive_closures.sh`
  (line 179) and `tests/nightly_status.py` are owned. `tests/case_select.py`, `tests/entities.py` and
  `tests/case_closures.json` are not. `dev/governance/rules/` is owned and is policy.
- 0011, P: the `record-writer` environment holds hpo-author's credentials (nightly.yml lines 625-640), so a P pull
  request is authored as pr-contract requires. W correctly carries `decision: owner`.
- Sibling designs: no other open `design/*` ref names case_select, case_closures or a nightly table writer.

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P3 (item rules-sync) -- `node tools/policy/rules_sync.mjs` regenerates
  `.claude/rules/*.md` as well as `.cursor/rules/*.mdc`, and the policy list names only the latter.
- Carry: R11-CI-CASE-SELECT-P3 (item land-onto-main) -- "land the copy" clobbers any entry main changed between T
  and T' (for example #3956 merging with its table re-recorded). Replace only the re-recorded entries on main's
  current table, per try. Mutant: write the whole copy.
- Carry: R11-CI-CASE-SELECT-P3 (item record-writer-reach) -- under P a second nightly job mints the `record-writer`
  environment. `tests/entities.py` lines 31851 and 31877 pin record-autofix's use of it, so extend the pin.
- Carry: R11-CI-CASE-SELECT-P3 (item overhead-ci) -- the +11.4% is a local Linux pair. Re-measure it on a runner
  before any later design cites it as a budget breach.
