Fix review: merge 1f895bc79fb7f4eb09184fea977f5f6563a751cc

bus-nonce: rev4022-1796239819
pending-ci: gate

Round 1 (first review; review scope full, no prior reviewed head).

## Evidence

- RESULT: head reviewed `1f895bc79fb7f4eb09184fea977f5f6563a751cc` (ev/HEAD.txt), the body's stated head; three-dot diff against merge base 5b5d86ff38 is five files: `tools/audit/seat/loop_ledger.py`, `round_metrics.py`, `round_metrics_selftest.py`, `instruments/loop_ledger.py.md`, `dev/programme/delivery/4022.md`. The range b20a7ac0..head adds only main's merge (17471615) and the delivery row.
- RESULT: governance roles unchanged between merge base and origin/main (`git diff <mb>...origin/main -- dev/governance/roles/` empty).
- RESULT: `git merge-tree --write-tree origin/main 1f895bc7` exits 0, tree 1e79175e (ev/merge_tree.txt): merges cleanly.
- RESULT: `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched; no claim file or golden fixture is in the diff.
- RESULT: the body's mutation proof re-run (ev/mutants.txt): replacing the kind branch with the base's `return "external"` fails the same 9 named checks; dropping `"title": r.get("display_title")` in `round_metrics.fetch_runs` fails the 2 named producer checks. Two extra targeted mutants are killed: non-code kinds read `external` (6 FAIL), an unparseable title reads `external` (3 FAIL).
- RESULT: at head `loop_ledger.py --self-test` prints `loop_ledger self-test: 0 failed` with the in-tree mutant table; `round_metrics.py --self-test` prints `round_metrics self-test: ok (with mutants)`; `tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `tests/closure.py select` prints `MODE: SCOPED -- 0 script(s) run, 37 scoped out` (ev/*.txt). These re-derive each figure the body quotes.
- RESULT: null controls checked: `NULL reds: a code run before an edit run at the head reads external` and the machinery-only push red plant pass at head, and the base check `a red and a later green run at one head_sha reads external` still passes.
- RESULT: the class is enumerated. ci.yml's `run-name` arms (review, kernel-points, label, edit, code) match `prelude.derive`'s return arms, and the self-test drives each non-code kind, code and three unparseable titles. The split agrees with `prelude.workset`, where any kind other than `code` re-judges without testing a tree. An unknown future kind reads `#<pr>`, consistent with that workset. `runs` is sorted by `_when` before `later` is built, so "first later green" is time order.
- RESULT: the cited ruling exists: `refs/heads/inbox/r11-pre-no-read-builders` INBOX line 1 `RULING` under mandate 6893738184 accepts departure (5), the unread product/machinery column on non-push runs.
- RESULT: owed reds (`merge_train.py owed-reds`) include `governance / policy-docs`. The body answers it as the inherited `machinery_ratchet` target red, which #4012 clears (orchestrator note). No other red was read at review time.
- CI: `merge_train.py classify 1f895bc7 --pr 4022` printed `WAIT 1f895bc79fb7f4eb09184fea977f5f6563a751cc pending: gate red: none` (rc 3) on every run from 19:36 to 20:06 UTC (ev/classify.log). No red was read; the relay posts this verdict once the head is green.

## Findings

- Follow-up: a surviving mutant on an added line: in the new re-judged arm of `gate_reds`' cause, replacing `k = key(r)` with `k = r.get("pr")` fails no self-test check (ev/mutants.txt). Every re-judge plant puts the pull request on the red row itself, so the documented fallback (the `pr` of another run at the head) is untested on this arm. It is pinned only on the sibling `#<pr>` arm, which shares the helper. Behaviour at head is correct; one plant (a red with `pr=None` and an edit green at its head naming `pr=5` reads `#5`) would kill it. Carry: R11-CLOSEOUT-CLEANUP
- Residual: a pre-existing survivor, not this PR's: dropping the `r.get("head_sha") and` guard in `at_head` fails nothing at head, and its counterpart at base 95e30c6d fails nothing either (ev/base_guard_mutant.txt). A completed run's listing always carries `head_sha`, and ruling (3) treated the step-4 head_sha clause as equivalent-mutant territory. Carry: dismissed: pre-existing at the base and near-equivalent (head_sha is always listed), under ruling (3)
