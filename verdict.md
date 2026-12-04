Fix review: merge 6e399fd041eb83fbb2ace76cb6d9f9fe85b7ad4d

bus-nonce: 7819079c2921e3ad68f63a9eb2840cd4
pending-ci: gate

Round 2 is a delta review over the reviewed head a27b6752862608fa8ecb2252067e1e7f4014c605. Its scope is the packet's `delta`.

## Previous findings

- Block M3 (empty `Third-party:` unpinned) is resolved. With `if (!tp || !tp[1])` -> `if (!tp)` applied at this head, the self-test exits rc 1: `FIXTURE VACUOUS: a present but empty \`Third-party:\` line drew 0 error(s)`.
- Block M8 (URL shape unpinned) is resolved. With `(?:pull|issues)\/\d+` -> `\/\d*` applied, the self-test exits rc 1: `the outside-certification arm on a pull URL with no number drew 0 error(s)`.
- M10 mutates the self-test's own assertion, not production. Its survival is expected, and the body records it.

## Findings

none

## Evidence

- Head reviewed: 6e399fd041eb83fbb2ace76cb6d9f9fe85b7ad4d. The PR API reports the same head, and ev/HEAD.txt holds it. The head is a merge of a27b675 and a10713f3c3, and `git diff a10713f3c3 <head>` is empty.
- The delta is test and comment only: the self-test block of `tools/policy/policy_lint.mjs` (`assertAcceptance`). No production (custom_components/) code changed, so the scope is not widened (fix-review.md step 12).
- Mutants at the head (ev/mutants.txt): the BASELINE exits rc 0 with `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`, which matches the body. M3 is KILLED. M8 is KILLED. M11 (`github\.com` -> `[\w.-]+`, so any host passes) is KILLED by the new off-host case. M12 (`!tp[1]` -> `tp[1] === undefined`) survives as an equivalent mutant: `THIRD_PARTY`'s capture group `(\S.*)?` is optional, so an empty line yields `undefined`, never `""`.
- The body's figure that a bare trailing `.../pull/` does not match `CERT_LINK` under M8 was re-derived: `https://github.com/o/r/pull/` gives false and `https://github.com/o/r/pull/new` gives true (ev/m8-trailing-slash.txt).
- `git merge-tree --write-tree origin/main <head>`: rc 0, a clean merge (ev/merge-tree.txt).
- Role contract currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- The packet's figure_lint reports 16 resolved, 0 not verified and 0 refused. carry_audit at the head reports 0 items.
- The budget raise was judged in round 1 under mandate 6893738184 and is unchanged in this delta. `budget-raise-gate` is red by design until the approval that follows this verdict.
- The checkout holds an untracked directory literally named `.git\n/` that this seat did not create. It was left untouched, since the brief forbids writing any branch but the return ref.
- CI: `merge_train.py classify 6e399fd041 --pr 4071` printed `WAIT 6e399fd041eb83fbb2ace76cb6d9f9fe85b7ad4d pending: gate red: none` on every run from 02:17:57Z to 02:51Z (ev/classify.log). It showed no introduced red. The review is complete, so the verdict carries `pending-ci: gate` for the relay. Reds read at the head: `budget-raise-gate` is by design and awaits the approval. `tests / nightly-status` is not in `owed-reds`.
