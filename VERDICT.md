Fix review: merge 1405c6d7706eefdec11ae711440e6a71652c284d

bus-nonce: 920734ee889c608d8add3b889ef5fef6
pending-ci: tests / closures, gate

## Round

First round (review scope: full; no reviewed head).

## Evidence

- RESULT head: measured 1405c6d7706eefdec11ae711440e6a71652c284d, merge base 456613c0cfa0b800cc1f82488e13e28901cadc49 (= origin/main at review); the body's head line names it. `git diff <mb>...origin/main -- dev/governance/roles/` is empty because the merge base is origin/main.
- RESULT merge: `git merge-tree --write-tree origin/main 1405c6d7` exits 0, with no conflict.
- RESULT roster provenance: the blob `dev/programme/rosters/wave-r11-groups.json` at the head (dd06e7d4e9) is identical to the blob at origin/handoff/audit-r11-roster (c67a91412b) and at 8e0dcda906. Main's last roster commit (079ac8dd90) is an ancestor of the roster branch, and main's blob a361aacfe9 appears in that branch's history, so the overwrite loses no edit made on main. By group count, main has 131 groups and the head 156: 0 removed, 25 added, including the 7 R11-D3-PINS-* groups.
- RESULT null control (body): `grep -c PINS-sysid` gives 4 at the head and 0 at origin/main, as the body states.
- RESULT carry-3881 deletion: all five fields (from, effect, control, remeasure, brief) of main's `dev/programme/carries/carry-3881.json` appear verbatim in R11-CARRY-D0-CONTINUATION (issues [3881]) at the head. Putting the file back at the head makes `node tools/policy/brief_lint.mjs` exit 1 with `TOTAL: 1 error(s) across 42 file(s)` and the error `carry: issue 3881 already has a live roster group ... Two destinations` (ev/brief_lint-carry3881-restored.txt). At the head it exits 0 with `TOTAL: 0 error(s) across 41 file(s)` (ev/brief_lint-head.txt), the figure the body quotes. Outside the roster, the only remaining `carry-3881` mention is the historical delivery row dev/programme/delivery/3892.md, not a citation.
- RESULT closures: `python3 tests/closure.py prune` at the head prunes 0 phantom entries, so it is a fixed point (ev/prune-head.txt). The tests/closures.json diff is exactly the one carry-3881.json line.
- RESULT mutation: n/a. The diff has no custom_components/, tools/ or test code: 4 files, all dev/programme/ JSON or md plus tests/closures.json. CI `tests / mutation` is success at the head.
- RESULT versions: VERSION, custom_components/ (manifest) and RELEASE_NOTES.md are untouched by the three-dot diff.
- RESULT claim files: untouched by the diff. env_drift is not owed because no fixture moved and no production code changed.
- RESULT figures: figure_lint reports 0 resolved, 0 not verified, 0 refused. carry_audit at the head reports 0 items.
- RESULT harness: no finder's harness is named. This is a roster data landing, not a finding fix, so steps 2, 3 and 6 have no harness or class to run.
- RESULT red checks: owed-reds (ev/owed-reds.txt) includes `tests / briefs`, `tests / closures` and `gate`. The body answers the earlier-head `tests / briefs` red (carry-3881's two destinations) and the earlier-head `tests / closures` PHANTOM, naming the cheaper detector as `tests/closure.py check` in prepr step 6, which PREPR_SKIP_CLOSURES=1 skipped. Both are fixed at this head: `tests / briefs` is success. `tests / nightly-status` is a failure but is not in the owed set, so no answer is owed.
- RESULT CI at the head: classify printed `WAIT 1405c6d7706eefdec11ae711440e6a71652c284d pending: gate red: none` on every run from 16:57 to 17:30 UTC, more than 30 minutes (ev/classify.log). It printed no context names. The live check runs show `tests / closures` (job 141419128301) still in_progress. `gate` (job 141419690985) concluded failure only as `FAIL run(s) [46285881649] at this head are still being judged; their gate decides`, which is an early refusal while run 46285881649 is unfinished, not a red. Every other required context is success. The pending-ci contexts above are read from the live checks because classify named none.
- RESULT review packet: rendered with REFUSE introduced-red (instrument-self-tests in_progress at render). Live, `governance / instrument-self-tests` concluded success at 17:13:32Z.
