Fix review: blocked 7f41ba584d7cbce922526c5d720e13c4dcda775a ci-red: the new sampled failing-span rows read a stale cs_mod bytecode, so case_select self-test fails 2 of 61 and tests/entities.py turns tests / fast (3.14) shard 1/4 red

bus-nonce: e8fdd50179128b5498ddfb8fd5361845

This is round 4 of #3956. Verdicts 84fccb2f55 (362356a680), e3365bbbe4 (8a72d142a4) and 32a15ae2db (12c87ed6ff) came before it, so a re-cut is owed from this round. I reviewed head 7f41ba584d7cbce922526c5d720e13c4dcda775a, base b34a7a2386. `review_carry.py 12c87ed6ff 7f41ba584d` prints FRESH-REVIEW. The authored delta is `git diff 68b9c9b5cd 2ee503c8ed` (tests/case_select.py, tests/entities.py, dev/audit/harnesses/ci3885_sampling.py), and the rest is main merges.

## Block

**1. The two new `_sampled_rows` failing-span rows fail at this head in CI's own toolchain. They also fail in CI.** In `tests/case_select.py` `_sampled_rows`, the self-test imports `cs_mod.py` in a child, which writes `__pycache__/cs_mod.*.pyc`. It then rewrites the file with `_MOD.replace("LIMIT = 3", "LIMIT = 4")`. That edit keeps the same size, and it lands within the same mtime second. The next child validates the stale .pyc by mtime and size, so it runs the old LIMIT = 3. The beta span passes, and `sampled` returns 0.

- Locally, with `/opt/hpo/venv-ci` python 3.14.7: `python3 tests/case_select.py --self-test` printed `CASE-SELECT SELF-TEST: 2 FAILED (61 checks)` on 4 of 4 runs. Both failing rows are "sampled: a FULL|SCOPED plan over a failing span returns the script's exit status 1", each with rc 0 (`ev/selftest.txt`).
- Null control: the same command with `PYTHONDONTWRITEBYTECODE=1` printed `PASSED (61 checks)` on 3 of 3 runs.
- `ev/pyc_demo.sh` and `ev/pyc_demo.txt` reproduce the mechanism in 4 lines: a same-size rewrite reads 3, not 4, and with bytecode off it reads 4.
- CI: `tests / fast (3.14, 1/4)` (job 141377279201, in the owed-reds set as `tests / fast (3.14)`) concluded failure. It prints `FAIL the case runner's self-test passes ...`, `CASE-SELECT SELF-TEST: 2 FAILED (61 checks)` and `1 of 2823 ENTITY CHECKS FAILED` from `tests/entities.py:45116` (`ev/ci-shard1-entities-red.txt`).

The body's `PASSED (61 checks)` at 47ef143844 does not reproduce here. A head that is red takes no merge verdict (C8).

What would settle it: make the fixture's edit independent of bytecode caching. Options are a child run with `-B` or `PYTHONDONTWRITEBYTECODE=1`, removing `__pycache__` between writes, or an edit that changes size (for example `LIMIT = 30`). Show a row that fails under the swallow mutants and passes at the head, with bytecode on, in the CI toolchain.

**2. The committed harness's `mutants` arm has no baseline control, so it reports kills over a red self-test.** At this head, with bytecode on, `python3 dev/audit/harnesses/ci3885_sampling.py mutants` prints `MUTANTS: 23 of 23 killed`, rc 0, while the unmutated self-test is already 2 FAILED (`ev/harness_mutants_default.txt`). Several "killing" rows it lists are the two baseline failures (for example under `rule (ii) edited removed`). So the body's `23 of 23 killed` is not evidence by itself. With bytecode off, the same arm prints 23 of 23 over a green baseline (`ev/harness_mutants_nobytecode.txt`), so the predicates themselves are pinned. The settlement is for the arm to run the unmutated self-test first and refuse to count kills on a red baseline. This is the harness this PR lands, so it is in scope (C5: harness).

## Red checks

- `tests / fast (3.14)` (owed) is red at this head on shard 1/4, from item 1. The body does not answer it, because the red came after the body was written: root-cause-detectable. `python3 tests/case_select.py --self-test` (about 9 s) is the cheaper detector, and it fails deterministically in the venv-ci toolchain this seat runs. The body reports it as PASSED, so the fixer's local environment likely differed (bytecode off, or slower timing). I record this as a likely (c) "process followed, did not produce the intended result", for the fixer's answer to confirm.
- `gate` reads failure in the check list. `merge_train.py classify` printed `WAIT 7f41ba584d... pending: gate red: none` on every run from 14:31 to 14:43 UTC (`ev/classify.txt`). I stopped waiting, because the block does not turn on CI: it is reproduced locally with a null control. `tests / nightly-status` is red but not in owed-reds (`ev/owed-reds.txt`).

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK. `role_pack.py render fix-review` rc 0. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty. review_packet REFUSE `introduced-red: unreadable` (instrument-self-tests in progress at render), so I re-read the live checks above.
- RESULT prior block (32a15ae2db): with bytecode off, the prior reviewer's driver `ev/rev_mutants.py` (sha1 89229ebfb96497e6bd358a90437462f0e26e077d) prints 7 KILLED, 0 SURVIVED. Each mutant is killed by the row the body names (`ev/rev_mutants_nobytecode.txt`). So the logic of the four new rows is right, and only their fixture is cache-dependent. With bytecode on, the same driver also prints 7 KILLED, but that is vacuous over the red baseline (`ev/rev_mutants.txt`).
- RESULT routes: `ci3885_sampling.py routes` printed `ROUTES at the tree: PASS (2)` and `ROUTE MUTANTS: 3 of 3 killed` (`ev/routes.txt`), matching the body. CI's `_csel_routes`/`_csel_keys` rows are `ok` in shard 1/4.
- RESULT merge: `git merge-tree --write-tree origin/main 7f41ba584d` exited 0 (`ev/merge-tree.txt`).
- RESULT version: the three-dot diff from b34a7a2386 touches no VERSION, manifest, RELEASE_NOTES.md or tests/golden/ path.
- RESULT forward-carry: `dev/programme/carries/carry-3885.json` exists at the head. carry_audit at the head: 3 routed, 0 unrouted (review packet).
- Finder's harness: none is named, because this is an owner-ruled CI item (#3885 item 2). `ci3885_sampling.py` is the fixer's, and I disclose it as the builder's.
- Figures not re-derived: the census, the 252/65 span table and the 612.6/588.2/619.6 s wall times. The block does not turn on them.
- Policy: the tests.yml `HPO_CASE_SEED` line still needs the owner's approval before merging. That approval is not this seat's to give.

## Findings

- Follow-up: the prior reviewer's out-of-tree `rev_mutants.py` (verdict/3956 evidence) also runs no baseline before counting kills, so it shares item 2's blind spot. It is not in the tree, so this PR settles nothing for it. A reviewer reusing it must run the unmutated self-test first. Carry: dismissed: an out-of-tree reviewer instrument, superseded once item 2's baseline check lands in ci3885_sampling.py

## Friction

none
