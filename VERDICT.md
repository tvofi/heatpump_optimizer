Fix review: blocked 9e752a42fd8e5f8cb4219ed151d91ea761d1e42c absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED 9e752a42fd8e changes 206 paths (main's delta through first parent 3bdce0ca23), not tools/ci/selftest_closures.json alone

bus-nonce: 279562caa5c8de6ba250669295013bee

## Block

Round 2, a delta over the reviewed head 50fb5520ef79. PR #4234 is the standing absorb PR. Its head ref is `handoff/selftest-absorb` and its three-dot diff against origin/main is `tools/ci/selftest_closures.json` alone (ev/diff_stat.txt), so fix-review.md's absorb clause governs. Under that clause, steps 1 to 16 are `selftest_absorb.py verify --repo-dir . --head 9e752a42fd8e5f8cb4219ed151d91ea761d1e42c`, and only `SELFTEST-ABSORB VERIFIED` is `merge`. At this head the verifier exits rc 1 with `SELFTEST-ABSORB VERIFY-REFUSED 9e752a42fd8e changes [...206 paths...], not tools/ci/selftest_closures.json alone`. The full line, with every path, is in ev/absorb_verify.txt. The first line above gives the count in place of the list.

Cause: the delta since the reviewed head is two hand commits pushed onto the bot's standing ref. They are 3bdce0ca23 (`closures: re-derive tests/features_cycle.py`) and the merge 9e752a42fd (`Merge origin/main into selftest-absorb`), both authored by hpo-fixer (ev/parents.txt). `verify` diffs `head^`..head. For this merge head, `head^` is the branch side 3bdce0ca23, so the diff carries all of main's delta. Its next check needs the head's own commit message to name `--at <parent>` and `--run` ids. A hand-made merge commit cannot satisfy that check, so no re-run of verify passes at this head, whatever the network. This is unlike round 1, where the artifact download was refused. The diff `head^2`..head (main dc0facba..head) is the table alone, +20/-3.

Remedy: regenerate the standing ref from current main with `selftest_absorb.py` (its absorb/push path), which gives a single bot commit whose message carries `--at` and `--run`. Then re-dispatch. Do not hand-merge main into `handoff/selftest-absorb`.

## Findings

- Follow-up: the standing absorb ref received hand pushes (a closures re-derive and a main merge, by hpo-fixer) that the absorb contract's mechanical review cannot verify by construction. The `--single` closures entry for tests/features_cycle.py is already on main: the three-dot diff no longer shows it. Carry: dismissed: resolved by the remedy in the block (regenerate the ref from main); no further destination owed

## Evidence

- Role-contract drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Previous verdict's finding (verify reported a network-refused artifact download as "no artifact") is not exercised at this head, because verify refuses before any download. Its routing is unchanged.
- `git merge-tree --write-tree origin/main <head>` rc 0: merges cleanly (ev/merge_tree.txt).
- No VERSION, manifest or release-notes heading change in the three-dot diff.
- `merge_train.py classify <head> --pr 4234` prints `WAIT ... pending: gate red: none` (rc 3) (ev/classify.txt). CI was not waited out, because the block does not depend on it.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s)` (ev/vacuous_probe.txt).
- review_packet's `head-ready` refusal came from a GraphQL 403 inside `classify --pr` at render. The live REST classify above reads WAIT.
