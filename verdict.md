Fix review: blocked 466c209d7bbad880f294b413228b90b6304adb7b harness: --propose-cause --group matches sibling groups by resume.pr instead of landing commit, so it reads lines that another group of the same merge owns
pending-ci: gate

Round 2, REPEAT of a finished job. **No fixer is needed.** This head was already judged on 26 December (refs/tags/archive/probe/pre-owner-bug-cause-466c209d-local, cfeb4254f2), its successor 202f187b323526914196ce4e3b62a8c036929e1b was approved (refs/tags/archive/probe/pre-owner-bug-cause-202f187b-local, f2529f4632), and both heads are in main through #4945. The queue offered the job again because its claim ref had been moved to refs/tags/archive/. This verdict re-measures the blocker and the owner's question; it is not a second full review.

## Blocking

1. **The shared-file refusal is bypassed at this head.** `main()` in `tools/audit/seat/loop_ledger.py:786` selects the groups of one merge by `resume.pr`; a batch merge whose groups keep their own numbers is missed. Re-measured with `--propose-cause 451b4804ef^1 451b4804ef --group R12-SEAM-plan-breach-surface`, roster e75b5f13d8, register f35866216b: this head reads 361 lines and lists candidates; 202f187b reads 0 lines and names the three files another group owns.
   Carry: dismissed: fixed in 202f187b and merged by #4945

## The point to judge: 1 of 371, 370 unread

- **Is a round close refused on that? Yes.** `--round 12 --require-recorded` at this head, same roster and register, exits 2 with 370 bug refusals. That run reads the published roster, which holds no cause rows. The archived verdict also applied bug-causes.json and still read 370 refusals (319 unconfirmed rows, 51 ids in no group); I did not repeat that arm.
- **Who fills the causes of the merged groups?** At this head no role contract says so. The tool accepts a reviewer or a root-cause seat as confirmer, never the fixer. On main today `orchestrator.md` section 9 has the orchestrator write `caused_by` for groups, not for each bug, and `dev/audit/rounds/round12/bug-causes.json` on main still holds 320 rows, 0 confirmed, 1 proposed. Two later jobs left results (refs/tags/archive/probe/pre-t-bug-cause-fill and pre-t-bug-cause-confirm); I did not read them or the current roster. So the order for the cause of EVERY bug is not shown as met by that file.
  Carry: dismissed: reported to the orchestrator here

## Note

- Note: queue-reoffer: `claim.sh` treats a job as taken only while refs/heads/claim/q12/<job> exists. Claims moved to refs/tags/archive/claim/q12/ count as free. At dispatch/q12-opus 0a8d52c2b2, 858 of 1014 jobs are in that state and come before most new work; 3 are truly unclaimed: 1011-review-r13-ci-time-3, 1012-fix-r13-tank-recovery-3, 1013-review-r13-stale-forecast-wind. Every fire of this queue will repeat finished work until the finished files leave the queue or claim.sh also reads the archived claims. This seat claimed no further job for that reason.
  Carry: dismissed: orchestrator's own queue, reported here

## Verified

- `loop_ledger.py --self-test` at this head: 0 failed, exit 0. It does not catch the blocker.
- The branch changes five files, none under `custom_components/`, and not `VERSION`, the manifest, the notes or a claim file. No install setup is reached, so the combination matrix has no row to compare and no plant run was made.

## Not checked

- The five round 1 findings one by one, the other self-tests, targeted mutants, the backfill reproduction, the architecture score: the archived verdict holds them.
- The live check runs and the red history.

RESULT blocker-lines-read 466c209d=361 202f187b=0
RESULT close-refusals-round12=370
RESULT queue-opus stale=858 free=3 total=1014
