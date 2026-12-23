Fix review: merge 4a2a3066092d6e152f2a86c0b1c7a221e96f8667

bus-nonce: ce4f2eace54ac252efe0acb334559fee

First round, full review, head 4a2a3066092d6e152f2a86c0b1c7a221e96f8667. The diff is one policy brief, `dev/governance/dimensions/DX0.md`, and its delivery row. The owner's code-owner review is still required.

## Findings

- Note: root-cause-unrecorded: `## Red checks` names gate job 158367284769 only. Gate job 158336075987 failed with the same line, and the cancelled `gate`, `arch-score` and `budget-raise-gate` jobs of 08:49Z are not named. No defect of the diff is behind any of them. Carry: dismissed: paperwork, the cause of every one is read below
- Note: figure: the body's corpus figure is 72286 tokens; `policy_lint.mjs --budgets` prints 72285 at this head. Both are over the 72206 cap and inside its 500 working band (72706), as the base's 72267 already was. Carry: dismissed: one-token drift in a body figure, decides nothing

## Evidence

RESULT card: the added sentence states card E12-N-DX0-READ's accepted proposal (unscored in every pushed evaluation, `keep` on NO-READ, yield read only in the owner's private record). It agrees with decision 0018's `keep` rule and with the DX0 rows of the round 11 and round 12 EVALUATION.json, both `keep` on NO-READ.
RESULT tightening: read clause by clause against the base; every scope item S1 to S5, tool path, closed path, null control and date is still there, and no obligation changed.
RESULT both ends: the search for "pushed evaluation|NO-READ|unscored" in the brief matches lines 14 and 15 at the head (rc 0) and nothing at the merge base c2f41ca8ac (rc 1).
RESULT mutation: `mutant_run.py --list` drew no mutant; the diff has no production line. No test pins the sentence: it is prose and the body claims no test for it. Budget control: two lines planted in the brief made policy_lint refuse it on both caps (61 over 60 lines, 813 over 799 tokens); restored.
RESULT figures: 59 lines and 3188 bytes at head, 58 and 3117 at base; 797/799 tokens at head, 779/799 at base. No budget file is in the diff.
RESULT local re-runs at the head, all rc 0: policy_lint (0 errors, 58 files), rules_sync --check, check-wave-script (310 passed), check_scopes --round 12 (card listed PARALLEL), ref_privacy --check and body-lines, structure, layout, claims hygiene, archscore (dS +0.0000 NULL). The closure selects 1 script, 43 scoped out, as the body says.
RESULT untouched: VERSION, manifest, RELEASE_NOTES.md, claim files, goldens, `custom_components/` and `tests/`.
RESULT class: a one-seam class, one brief, one sentence; the card names no other path. No finder's harness exists for it, since the card records "none applies: no tracked read exists by rule".
RESULT merge: `git merge-tree --write-tree origin/main` is clean.

CI: classify prints `RED 4a2a3066092d6e152f2a86c0b1c7a221e96f8667 pending: none red: gate`. The latest gate jobs, 158438050737 and 158440620643, were cancelled at 08:49Z under the owner's queue order. The two failed gate jobs each printed only "run(s) [51238562919] at this head are still being judged; their gate decides", and that run was then cancelled in its own gate job after its other lanes had concluded success or skipped (`sweep-self`, which follows `gate`, was cancelled with it). `arch-score` and `budget-raise-gate` each succeeded three times at this head before the cancelled fourth run.
Stand-in at this exact head: refs/heads/ciproxy/4865-4a2a3066, commit 8fb2a1b91058669e857b3ad7efd64e6a16db27ed, VERDICT: PASS (run.sh rc 0, 49 self-test steps rc 0). Its own note records six `FAIL hb:positive_control` lines from retry tries of a timing check that then passed, and a first self-test replay voided for a missing scope file and re-run in full. I re-derived its merged tree ecf0dc2525 from main 733cc7fc7f and this head. By the dispatch note the cancelled gate is not blocked on.
Batch r12-t2 also holds this head. Its parts a, b and c pass. Part d is red on class_ratchet's N-swallowed-failure through commit 42bcd739fe, which is not in this head; class_ratchet at this head exits 0. Parts e and f had not reported.
