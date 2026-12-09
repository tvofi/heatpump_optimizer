Fix review: blocked d6a361f9ab2356a04e93a19b546ccde13b464ae8 mutation-vacuous: corpus_mirror.py:577 wiki depth-1 fetch, :130 review-thread comment body, :634 manifest reset on a scope change each survive the self-test

bus-nonce: 9dcba5276f39435fa4061bfe105b6859

## Block

Three lines this diff adds in `tools/audit/seat/corpus_mirror.py` carry behaviour the body states, and reverting each one leaves `python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants` green. That command is the body's own killing command. Survivors at d6a361f9ab2356a04e93a19b546ccde13b464ae8:

- `tools/audit/seat/corpus_mirror.py:577`: the wiki fetch. The body says "the wiki fetched `--depth=1` at its `HEAD`". Reverted to the base line (`fetch -q --prune <wiki> +refs/*:refs/*`, the wiki's whole history and every ref), the self-test is still green. `mutant_run.py --probe ... --mutant 'tools/audit/seat/corpus_mirror.py:577 LINE_REVERT'` prints `SURVIVED tools/audit/seat/corpus_mirror.py:577 LINE_REVERT: not killed, so no proof`. No case drives `has_wiki`, so the history the owner order excludes can come back silently.
- `tools/audit/seat/corpus_mirror.py:130` (`ITEM_FIELDS`, `reviewThreads ... nodes{databaseId author{login} path body}`): deleting `body` from the review-thread comment node is green. The case "no query asks edits, a timeline or a status" checks `all("body" in d_ ...)` over the whole document, and the issue-comment and review nodes still hold `body`. So the review-comment bodies that the body says S3 reads ("review-thread comments with their bodies") are unpinned.
- `tools/audit/seat/corpus_mirror.py:634` (`self.man = {"sources": {}}` in the scope-change branch): deleting it is green. The scope-cursor cases write only `cursor.json` and no `MANIFEST.json`, so a manifest kept from the windowed scope (S5's `run logs` and `artifacts` units, S2's `refs` and `force-pushed commits` units with their counts) would survive the new pass, and no case shows it gone.

What would settle each one: a case that fails on its revert for the reason the body states. For example, a stub with `has_wiki` whose git calls must be exactly one depth-1 fetch of `HEAD`; a per-node check that each comment, review and review-thread comment node asks `body`; and an old-scope case that carries a `MANIFEST.json` holding window-era units, whose new manifest holds none of them. Alternatively, a `survivor_triage` in the body for any line you judge to need no case.

## Findings

- Residual: earlier passes' main tips stay in `corpus/git`. A depth-1 fetch into the existing bare mirror replaces the ref but keeps the previous tip's objects. Reproduced: two passes over a two-commit source leave `git cat-file -t <first tip>` = `commit` (ev/old_tip_residue.txt). A scout over the tree found no reader that enumerates objects outside the refs (no `--batch-all-objects`, `--unreachable` or `fsck` on `corpus/git`), so today it is residue rather than a read. It contradicts "no commit before the tip" for anyone who reads the object store. A `git gc --prune=now` (or a fresh bare repo per pass) after the fetch would close it, and the wiki mirror has the same shape. Carry: R11-DX0-MIRROR-CURRENT
- Residual: the asset files of a release deleted since an earlier pass stay under `corpus/assets/` and in `cur["items"]["release assets"]`. `each()` takes the universe as `set(ids) | set(done)`, and `done` keeps answered ids across passes. So the S4 denominator and files keep a release that no longer exists. A new pass could drop the kept ids and files that are no longer listed, as the item-batch files are dropped at `corpus_mirror.py:535`. Carry: R11-DX0-MIRROR-CURRENT

## Evidence

- RESULT: head d6a361f9ab2356a04e93a19b546ccde13b464ae8 checked out detached in a fresh worktree. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the role contract read is current.
- RESULT: `merge_train.py classify d6a361f9ab2356a04e93a19b546ccde13b464ae8 --pr 4193` printed `GREEN d6a361f9ab2356a04e93a19b546ccde13b464ae8 pending: none red: none` (rc 0). The red `tests / nightly-status` is not in `merge_train.py owed-reds`, so it is owed no answer.
- RESULT: `git merge-tree --write-tree origin/main d6a361f9ab2356a04e93a19b546ccde13b464ae8` exits 0, a clean merge.
- RESULT: `python3 -I tools/audit/seat/corpus_mirror.py --self-test` prints `corpus_mirror self-test: ok (with mutants)` with 83 `mutant killed` lines, matching the body's 83. `owner_only.py --self-test` prints `owner_only self-test: ok (with mutants)`, matching the body.
- RESULT: the body's mutation proof reproduced: `PROOF tools/audit/seat/corpus_mirror.py:569 LINE_REVERT: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit` (ev/mutant_probe_569.txt).
- RESULT: the round's vacuous probe prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. It reads only `custom_components/`, so it says nothing about this tools-only diff. The survivors above come from this reviewer's own mutants.
- RESULT: own mutants, `--self-test --no-mutants` per mutant (ev/own_mutants.txt). Killed: the code-scanning and secret-scanning `?state=open` reverts (by "the alert lists ask open alerts only"), and the S4 and S5 scope lines suppressed. Survived: wiki depth, review-thread `body`, manifest reset. The `mutant_run.py` LINE_REVERT probe confirms :577 (ev/mutant_probe_survivors.txt). For :130 and :634 it printed no PROOF or SURVIVED line within its 100 s bound, so those two rest on the deletion mutants in ev/own_mutants.txt, which are this reviewer's driver, not the finder's.
- RESULT: `VERSION`, the manifest version, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff. No claim file is touched, and none is owed.
- Not re-derived: the live figures (95 s and 58 calls at the head, at least 1279 calls at the base, 81 open items, 198 releases) depend on a live GitHub read. This seat ran no live mirror, so they are not verified here.
- Finder's harness: none is named (packet: "Finder's harness: none named"). The change is an owner order on scope, and its harness is the self-test, which is the fixer's.
- D12: the diff touches no `custom_components/` or `www/` path, so no D12 combination matrix is owed.
- Note: policy-approval: `dev/governance/dimensions/DX0.md` is policy and needs the owner's approving review at the head. The body names mandate 6893738184. The approval is not this verdict's.
- Round: first review of this PR.
