Fix review: merge cd7dbf87cc62f47f33ff92ee96d51fff86375e7c

bus-nonce: 5923608550f2222e32536d781235c5bd
pending-ci: gate

## Round

First round (review scope: full, no prior reviewed head).

## Findings

- Residual: the self-test arm leaves the first segment's letters-after-the-digit tail untested: the mutant `GROUP_NAME = r"[A-Z]+[0-9]+(?:-[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)+"` (dropping `[A-Z0-9]*`) passes `roster_lib.py --self-test` (134 checks, 0 failed) yet matches 888 of the 900 roster ids instead of 900, losing every `W4D-*` id (ev/mutants.txt, ev/survivor-corpus.txt). Control: the same corpus command at the head prints 900 of 900. Precondition for the next part (the live group after-edged on R11-CARRY-PREDICT; R11-CARRY-PREDICT itself is not receivable at either roster ref, carry_audit BAD-DEST): readers route `W4D-*` ids only if the arm pins one, so add a `W4D-` id to the positive arm and show the mutant above red before handoff. Carry: R11-CARRY-PREDICT-P2

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main cd7dbf87cc62f47f33ff92ee96d51fff86375e7c` exit 0, no conflict (ev/checks.txt).
- RESULT version: VERSION, manifest and RELEASE_NOTES.md untouched over the three-dot diff.
- RESULT mutation: the fixer's two mutants reproduce exactly (base shape red on R11-SEAM-store-cells, R8-I1a, R9-F1.10; `\S+` red on the null-control arm). Of ten further own mutants, eight go red (each sub-feature: digit requirement, dotted segment, lower-case segment, mandatory dash segment, leading lower-case, space, optional dash, empty segment); two survive on the first segment's tail (one has no corpus effect, 900 of 900; one is the Residual above). Restored file: 134 checks, 0 failed.
- RESULT figures: corpus command prints `900 900 786`, matching the body. `git grep -c GROUP_NAME origin/main` prints nothing, rc 1. At cd7dbf87cc62f47f33ff92ee96d51fff86375e7c the grep also prints `dev/programme/delivery/4074.md:1` beside `roster_lib.py:8`; the body measured the authored head 54b0cadd, whose only difference from cd7dbf87cc62f47f33ff92ee96d51fff86375e7c is that row (`git diff --stat`).
- RESULT byte-identity: `git diff e17de68bb5 54b0cadd -- tools/audit/seat/roster_lib.py` changes exactly 10 lines, as the body states.
- RESULT structure: STRUCTURE RATCHET PASSED. closure select: MODE: SCOPED -- 1 script(s) run, 37 scoped out. Claims hygiene origin/main ok.
- RESULT finder's harness: none named. This is a tooling shape constant whose finding is roster carry 7; the roster self-test and the corpus command are the fixer's instruments. Behaviour change: none, no reader on main.
- RESULT forward-carry: the body states Forward-carry none; carry 7's readers are deferred to #4062 (p2) in the same group, which the split names.
- RESULT CI: `merge_train.py classify cd7dbf87cc62f47f33ff92ee96d51fff86375e7c --pr 4074` read WAIT from 01:41Z to 02:14Z (about 33 min, ev/classify-log.txt), last line `WAIT cd7dbf87cc62f47f33ff92ee96d51fff86375e7c pending: gate red: none`; returned with `pending-ci: gate` by the brief. Live check-runs at 02:14Z (ev/check-runs.txt): every required context green except `gate` (completed failure 01:48:07Z, empty output, which classify reads as pending) and `pr-contract / pr-contract` still queued. `tests / nightly-status` is red and outside the `owed-reds` set (ev/owed-reds.txt), so it is owed no answer and blocks nothing.
- RESULT red checks: no owed red concluded at this head; the body's `## Red checks: none` agrees with classify's `red: none`.
- RESULT checkout: the primary checkout holds an untracked path named `.git\n/` that this seat did not create; a stop hook asked for it to be committed and pushed, and the seat refused, because the brief allows pushes only to the probe ref.
