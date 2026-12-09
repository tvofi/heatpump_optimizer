The DX0 corpus mirror reads the repository's present published state only (owner order, tvofi 2026-12-09, amended ~00:15Z: main only, open issues and pull requests only). `WINDOW_DAYS` and the `--since`/`--full` flags of both `corpus_mirror.py run` and `owner_only.py launch` are removed, not kept as a mode.

- **S2**: one `git fetch --depth=1` of `refs/heads/main` into `corpus/git`, then `git gc -q --prune=now`, so an earlier pass's tip keeps no object in the kept bare mirror; no `ls-remote`, no other ref, no force-push activity list, no fetch by SHA. A failed prune is a not_reached line of the source.
- **S3**: `issues?state=open` (open issues and pull requests), then one GraphQL query per `GRAPHQL_BATCH` open items asking each item's comments, reviews and review-thread comments with their bodies as they read now. The query no longer asks `userContentEdits`, `timelineItems` or `statusCheckRollup`. The issue-events, issue-comment, review-comment and commit-comment lists are gone. A row the list serves that is not `open` is dropped client-side. Every new pass asks every batch again, because GraphQL serves no ETag and the present state is what the last pass read.
- **S4**: every present release and each asset under the size cap (a `.zip` asset is extracted through `safe_extract`, so the archive refusals keep a live caller now that S5 is gone); the site crawl; the alert lists asked `state=open`; labels and milestones (moved from S3); the wiki fetched `--depth=1` at its `HEAD`, then pruned as S2 is. A release asset no longer listed (its release deleted) is dropped from the kept answers, with its file or extracted directory under `corpus/assets/`, so the `release assets` denominator counts the listed assets only. The drop runs only after a releases list read whole: a list walk that ended on a failed page keeps every asset and writes one not_reached line saying so (verdict/4193's finding at `d7ed6e0a`, built in this PR).
- **S5**: nothing; it writes its one line.
- Each source writes exactly one `current state:` not_reached line naming what the scope leaves out and its enumerator.
- **Old cursors**: a cursor without `scope: current state` (written under the window, or before it) resumes nothing. The run clears the corpus that scope stored, starts a new pass and prints one line saying so.
- **Pages**: a new pass resets each list's stored page count, so an open list that shrank counts no page past its end.
- **A failed list is not an empty one**: `Mirror.listed(name)` reads a list as whole only when this pass's walk ended with every page answered; a failed page marks the list `failed`, the per-pass reset clears the mark. S4's stale-asset drop and S3's stale-batch drop (the stored `graphql/items` files of keys not in this pass's partition) each run only on a whole list; otherwise every kept unit stays and one line says so.
- **Refusals kept**: the budget floor, pause and resume, `safe_extract` and its archive rules, and the host-path failure boundary, each with its self-test, now driven through zip release assets where they ran through S5's logs.
- **Planted cases**: a closed issue served by the list reaches no batch, and the stub's past runs are never asked (`current state S3`, `current state S5`).
- **Docs**: `corpus_mirror.py.md`, `owner_only.py.md` and `DX0.md`'s universe paragraph say the same.

`DX0.md` is policy: it merges on the owner's approving review (mandate 6893738184 covers it).

Continuation: the predecessor seat (fired 00:09Z under the pre-amendment brief) pushed `a0273fa7d0` (00:35Z) and `c44a1f2ea9` (00:43Z) to `handoff-wip/r11-dx0-mirror-current` after this seat's start-up fetch found the ref absent. Both are merged, not force-pushed over (`560975f03e`, `dc360d9a1e`).
- This seat's `corpus_mirror.py` and `owner_only.py` are kept: the same design, cut to main, the self-test green with every mutant killed.
- The predecessor's `DX0.md` and instrument pages are kept, edited from "every ref and tag tip" and "open milestones" to main only and milestones as they are now.
- Its cleared corpus on an old-window cursor is taken into this seat's code.

Alternatives considered:
- Keep `safe_extract` uncalled once S5 left: dead code, a refusal tested only on itself. Lost to extracting zip release assets, which are the integration's published payload.
- Leave the earlier scope's corpus in place on an old cursor: the seats would read history the scope excludes. Lost to clearing it.
- Read S3 comments through the repository-wide comment lists: these list every issue's comments, closed ones included, so history. Lost to asking GraphQL per open item.

## Head

`6565083d30e4e2b13bd0324cbf2b54fb20dfebc4` is `cabaf17bd944d6b693a06bdfdde78e82eed43f6a` plus three commits, on `origin/main` `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`, measured 2026-12-09T16:05Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict (rc 0), so main is not merged. The PR's live head `3443479585` merges `cabaf17bd944d6b693a06bdfdde78e82eed43f6a` with an identical tree (`git diff cabaf17bd944d6b693a06bdfdde78e82eed43f6a 3443479585` is empty). The commits build verdict/4193's finding at `d7ed6e0a` (a failed releases list wipes the kept assets) in this PR, and its S3 sibling:
- `Mirror.pages` marks a list `failed` when a page read fails; the per-pass list reset clears the mark.
- `Mirror.listed(name)`: whole only when the walk is `done` and not `failed`.
- `s4`'s stale-asset drop (kept answers and `corpus/assets/` files) and `s3`'s stale-batch drop (kept batch answers and `graphql/items` files) run only when their list (`releases`, `issues`) is `listed`. Otherwise each writes one not_reached line: `release assets: the releases list was not read whole, so no kept asset is dropped this pass` or `item batches: the open issue list was not read whole, so no stored batch is dropped this pass`.
- The module docstring and `corpus_mirror.py.md` say the drop needs a releases list read whole.
- Self-test: three cases (`current state S4 a failed releases list`, `... stays failed on a resume`, `current state S3 a failed issue list`), eight table mutants, and the needles of `new pass` and `pages of a shorter list` re-anchored to the reset line that now also clears `failed`.

The class (`fixer.md` step 8). Rule: every deletion in the mirror's code above `SELF_TEST_MARK`, `awk 'NR<786' tools/audit/seat/corpus_mirror.py | grep -nE '\bdel |\.unlink\(|rmtree\(|\.pop\('`, 13 sites at the head:
- `:551`, `:554` (S3 batches) and `:579`, `:582` (S4 assets): keyed on a list read. They are closed in this diff, gated on `listed`.
- `:662` (the corpus cleared on a scope change): keyed on the cursor's `scope`, so no list read is involved.
- `:669` (batch answers popped at a new pass) and `:672` (unanswered states deleted at a new pass): per-pass resets of answers that are asked again. No file is deleted, and no list is involved.
- `:276` (a refused archive's partial extraction removed): keyed on the archive's own refusal.
- `:162`, `:435`, `:620`, `:679`, `:718`: in-memory values (a cost scale, an answer's `rateLimit`, the crawl queue, a legacy manifest key, an environment copy). None of them is a stored unit.

Alternatives considered:
- Make `pages` return `(items, whole)`. It lost because it changes every caller's shape (S3, S4 and five alert or label lists) for two readers. The mark sits on the cursor state that `pages` already owns, and the resume reads it.
- Drop only the assets of pages that answered. It lost because an asset's release row can be on a page that failed, so absence from the pages that answered proves nothing.

The previous head:

`cabaf17bd944d6b693a06bdfdde78e82eed43f6a` is `50bba18b4926cd9531ff33382c1e5af5cf261cdd` plus one commit, the repair of verdict/4193's block at `50bba18b` (mutation-vacuous), on `origin/main` `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`, measured 2026-12-09T15:05Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict (rc 0), so main is not merged. The commit changes only the self-test half of `tools/audit/seat/corpus_mirror.py` (below `SELF_TEST_MARK`); the mirror's code is byte-identical to `50bba18b`'s (`git diff 50bba18b HEAD -- tools/audit/seat/corpus_mirror.py` touches no line above the mark):
- `Stub.gc_fail`: every `gc --prune=now` the stub answers 128.
- case `current state prune failed`: a pass over S2 and S4 with `has_wiki` and `gc_fail` must leave exactly one `the prune of git failed` line in S2's not_reached and exactly one `the prune of wiki.git failed` in S4's; the clean S2 pass and the clean wiki pass must leave none.
- two table mutants: `prune failure reported` (the `self.missed` call at `:532` made a bare tuple) and `prune exit code read` (`[0]` to `[1]` at `:531`).

The previous head:

`50bba18b4926cd9531ff33382c1e5af5cf261cdd` merges the authored code head `ad35a5b997ab53a960d1d4f13f6eb0d6eb5cdee1`.

`ad35a5b997ab53a960d1d4f13f6eb0d6eb5cdee1` is `6f81ba5c5d47eb8767208db34544db420b16971b` plus one commit, the CI repair below, on `origin/main` `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`, measured 2026-12-09T12:59Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged. That commit changes only `tools/audit/seat/corpus_mirror.py`:
- `node_fields` strips `\(first:\d+\)`, the one argument list a `nodes{}` level of the item query carries, in place of the general `\([^)]*\)`, which `tests/doc_claims.py` also holds and the agreement lane refused as an unregistered shared grammar.
- `git_source` and the self-test's bare builder build their repositories through `tests/throwaway_git.py`, as `new_bare` already did. The self-test's environment is `throwaway_git_env()`, not a hand-built copy. One `throwaway_git()` resolver replaces the per-site `tests/` path insert. The mutant runner copies the helper beside each mutant, as it copies `gh_read.py`.

Alternatives considered for the grammar: register `\([^)]*\)` as `not-a-concept` in `tools/policy/agreement.mjs`'s `SHARED_GRAMMARS`. That lost because it edits a policy-owned registry, and the narrower grammar states what `node_fields` actually strips.

The authored code head before this repair:

`6f81ba5c5d47eb8767208db34544db420b16971b` merges the authored code head `cee85aae5cab4becb77fe9263001966b04c211ae`.

`cee85aae5cab4becb77fe9263001966b04c211ae`, on `origin/main` `11409a606b93b5972910688360c0a1b252dcc870`, measured 2026-12-09T08:59Z. It is `d6a361f9ab` plus two commits (no merge: `git merge-tree --write-tree origin/main HEAD` reports no conflict). The live-figure runs below were taken at `dc360d9a1e` on `origin/main` `2d1d24a48c`, 2026-12-09T00:48Z-01:16Z, and were not re-taken: this delta adds a `git gc` after each depth-1 fetch and a drop of unlisted assets, and changes no API call.

## Mutation proof

This repair, at `6565083d30e4e2b13bd0324cbf2b54fb20dfebc4`, each run as `python3 tools/audit/seat/mutant_run.py --probe --diff cabaf17bd944d6b693a06bdfdde78e82eed43f6a...HEAD --timeout 300 --mutant 'tools/audit/seat/corpus_mirror.py:<line> <op>' --cmd 'python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants'`. Every production mutant that `--list` draws for the delta is included (18, enumerator: `mutant_run.py --list --diff cabaf17bd944d6b693a06bdfdde78e82eed43f6a...HEAD` filtered to lines above `SELF_TEST_MARK`):

      PROOF tools/audit/seat/corpus_mirror.py:463 LINE_REVERT: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:668 LINE_REVERT: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:463 CONST_SWAP: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:668 CONST_SWAP: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:463 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:668 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:479 RETURN_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:549 GUARD_OFF: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:553 GUARD_OFF: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:554 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:556 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:577 GUARD_OFF: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:581 GUARD_OFF: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:582 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:584 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:478 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:551 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:579 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit

Control: at `d33e94a6bb` (the fix and its docs, before the resume case), `:463 CONST_SWAP` and `:463 STMT_DEL` printed `SURVIVED` (each leaves `done` false, and a resume walks the failed list again). The case `... stays failed on a resume` was added for them and kills both. Each of the eight new table mutants is pinned and killed by the case named for its reason: `releases drop gated`, `releases kept said`, `list failure recorded` and `list failure read` by `a failed releases list`; `issues drop gated` and `issues kept said` by `a failed issue list`; `list failure ends the walk` by `stays failed on a resume`; `list failure reset` by `the next whole list drops again`. The mutvac2 pair stays killed: `ok   mutant killed: prune failure reported (by 'a gc that fails is exactly one not_reached line')` and `ok   mutant killed: prune exit code read (by 'a gc that succeeds is none')`.

Failing test first: the head's self-test half was spliced onto `cabaf17bd944d6b693a06bdfdde78e82eed43f6a`'s code half (split at `SELF_TEST_MARK`) and run with `--self-test --no-mutants`. It returned rc 1, and its only `FAIL` lines are the three new cases. At the head, the same command returns rc 0.

The finding's harness, verdict/4193 at `d7ed6e0a` `evidence/relfail.py` (sha1 `53aa33d711f995f96c2e186ca685d40ff6367396`), run as `python3 -I relfail.py <worktree>`:
- at `cabaf17bd944d6b693a06bdfdde78e82eed43f6a`: `pass2 (releases list 502) rc 0 assets [] kept []`, release assets unit universe 0, examined 0.
- at `6565083d30e4e2b13bd0324cbf2b54fb20dfebc4`: `pass2 (releases list 502) rc 0 assets ['900', '901', '902'] kept ['900', '901', '902']`, release assets unit universe 3, examined 3. S4's not_reached holds `releases page 1: error: HTTP 502` and `release assets: the releases list was not read whole, so no kept asset is dropped this pass`.
- Null arm: pass 1 (the list answered) reads `assets ['900', '901', '902']` at both ends.

Vacuous probe (round note): `python3 vp.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body BODY.md` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`. It reads only `custom_components/`, so the probes above are the proof.

The repair of the `50bba18b` block, at `cabaf17bd944d6b693a06bdfdde78e82eed43f6a`, each run as `python3 tools/audit/seat/mutant_run.py --probe --diff 0f62c9d2cc74fede129f514a484e58f5d0f5da92...HEAD --timeout 300 --mutant 'tools/audit/seat/corpus_mirror.py:<line> <op>' --cmd 'python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants'`, the verdict's own two mutants:

      PROOF tools/audit/seat/corpus_mirror.py:532 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:531 CONST_SWAP: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit

Control: at `50bba18b`, the same command printed `SURVIVED` for both (verdict/4193 at `d7ed6e0a`, `evidence/mutant_probe_survivors.txt`). Pinned in the self-test's table, each killed by the new case for the reason stated: `ok   mutant killed: prune failure reported (by 'a gc that fails is exactly one not_reached line')` and `ok   mutant killed: prune exit code read (by 'a gc that succeeds is none')`.

The earlier rounds:

The CI repair at `ad35a5b997ab53a960d1d4f13f6eb0d6eb5cdee1`, against `6f81ba5c5d47eb8767208db34544db420b16971b`:
- `tools/audit/seat/corpus_mirror.py:1009 CALL_DEL` (the `throwaway_git_init` call in `git_source`): `python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff 6f81ba5c5d47eb8767208db34544db420b16971b...HEAD --mutant 'tools/audit/seat/corpus_mirror.py:1009 CALL_DEL' --cmd 'python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants'` printed `PROOF tools/audit/seat/corpus_mirror.py:1009 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit`.
- `tools/audit/seat/corpus_mirror.py:1002 LINE_REVERT` (the grammar): `mutant_run.py --probe` reads it `VACUOUS ... rule A`, because its killing check, the agreement lane, is not a file the diff changes. So it was mutated by hand. With the line reverted to `\([^)]*\)`, `python3 -I tools/policy/agreement_py.py --out agr.json && node tools/policy/agreement.mjs --py-json agr.json` printed `UNREGISTERED  "\\([^)]*\\)" in tests/doc_claims.py, tools/audit/seat/corpus_mirror.py`, `AGREEMENT REFUSED` and rc 1. Restored, it printed `AGREEMENT ok`.
- The two raw `git init` sites: `python3 -I tests/throwaway_git.py --check` printed `2 raw git init or clone site(s) refused` at `6f81ba5c` and `0 ... refused, 0 stale allow entries at HEAD` at `ad35a5b997ab53a960d1d4f13f6eb0d6eb5cdee1`.

The earlier repair, at `cee85aae`:

The repair of the `d6a361f9` block (mutation-vacuous): each line below now fails a self-test case for the reason the body states. `B=2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`, each run as `python3 tools/audit/seat/mutant_run.py --probe --diff $B...HEAD --timeout 300 --mutant 'tools/audit/seat/corpus_mirror.py:<line> <op>' --cmd 'python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants'` at `cee85aae5cab4becb77fe9263001966b04c211ae`; the lines are re-anchored from the verdict's.

- the wiki fetch (verdict `:577`), case `current state S4 wiki`, a stub whose repository row has `has_wiki` and whose git calls must be exactly one depth-1 fetch of the wiki's `HEAD` and its prune:

      PROOF tools/audit/seat/corpus_mirror.py:593 LINE_REVERT: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit

- the manifest reset on a scope change (verdict `:634`), case `scope manifest`, an old-scope corpus carrying a `MANIFEST.json` of window-era units (S5 `run logs`, `artifacts`; S2 `refs`, `force-pushed commits`) whose new manifest, in memory and on disk, holds none of them. `--list` draws no `LINE_REVERT` for an added line with no base counterpart, so the drawn deletion:

      PROOF tools/audit/seat/corpus_mirror.py:652 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit

- the review-thread comment `body` (verdict `:130`, now `:133`): inside the `ITEM_FIELDS` string, so `--list` draws no mutant there (HAND-OWED). The self-test table's `review-thread body` mutant deletes `body` from that node: `ok   mutant killed: review-thread body (by 'review-thread comment node asks body')`, case `current state S3 nodes`, which reads every `nodes{...}` selection of each query asked and requires, per item, the four comment-like nodes (issue comments, pull-request comments, reviews, review-thread comments) to ask `body`.
- the residuals built here:

      PROOF tools/audit/seat/corpus_mirror.py:525 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:531 GUARD_OFF: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:596 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:569 STMT_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit
      PROOF tools/audit/seat/corpus_mirror.py:572 CALL_DEL: killed by tools/audit/seat/corpus_mirror.py, which the diff changed; green on the head and on an inert edit

  `:525` (the S2 prune call) fails `current state S2 real git`: a real bare mirror, two passes over a `file://` source one commit on, must hold the second tip and `git cat-file -e <first tip>` must fail. `:531` and `:596` fail the stub prune cases; `:569` and `:572` fail `current state S4 assets` (pass 2 over a release list without asset 902).

The alert-list proof of the earlier round, re-anchored (`:569` then, `:586` now), was not re-run.

The self-test's own table: `python3 -I tools/audit/seat/corpus_mirror.py --self-test` prints `corpus_mirror self-test: ok (with mutants)` with 91 `mutant killed` lines and 0 `FAIL` (enumerator: `grep -c "mutant killed"` over its output; 83 at `d6a361f9`). The eight new: `scope manifest reset`, `wiki depth one`, `review-thread body`, `prune after S2`, `prune run`, `wiki pruned`, `assets kept dropped`, `asset files dropped`. `python3 -I tools/audit/seat/owner_only.py --self-test` prints `owner_only self-test: ok (with mutants)`.

Vacuous probe (round note): `python3 vacuous_probe.py --repo . --head HEAD --base $B` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; it reads only `custom_components/`, so it says nothing of this tools-only diff, and the probes above are the proof.

The prune, checked outside the self-test as its control: a bare mirror fetched `--depth=1` twice over a source one commit on holds the first tip (`git cat-file -t` prints `commit`) before `git gc -q --prune=now` and not after (`could not get object info`), `rev-list --count` 1, and the `shallow` file drops the old boundary.

## Null control

- **The Pages crawl**, a source the change does not touch. The base mirror with `--only S4` (the crawl is in S4) and the head run read the same site map: one entry, `gone`, 0 pages stored at both ends. `tvofi.github.io` answers no connection from this container (`site cd28d6902bd5: HTTP 0` in both manifests), so the live control is degenerate. That is why the offline arm is added.
- **Offline arm**: the self-test's `site:` case, the stub crawl with a dead link, is `ok` at the base tree and at the head.
- **Comparability**: this container's proxy refuses GraphQL and the three alert endpoints (HTTP 403 at both ends), so neither run's S3 batches or alert pages hold content. Both runs pay those calls identically, so the call counts compare and the corpus contents do not.

## Figures

At `6565083d30e4e2b13bd0324cbf2b54fb20dfebc4`, 2026-12-09T16:05Z:
- `python3 -I tools/audit/seat/corpus_mirror.py --self-test`: `corpus_mirror self-test: ok (with mutants)`, rc 0, 101 `mutant killed` lines, 183 `ok` lines, 0 `FAIL` lines (enumerator: `grep -c` of each prefix over its output; 93, 172 and 0 at `cabaf17bd944d6b693a06bdfdde78e82eed43f6a`; the deltas are the 8 table mutants and the 3 cases).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 1 script(s) run, 39 scoped out` (`tests/entities.py`).

Earlier heads:

At `cabaf17bd944d6b693a06bdfdde78e82eed43f6a`, 2026-12-09T15:05Z:
- `python3 -I tools/audit/seat/corpus_mirror.py --self-test`: `corpus_mirror self-test: ok (with mutants)`, rc 0, 93 `mutant killed` lines, 172 `ok` lines, 0 `FAIL` lines (enumerator: `grep -c` of each prefix over its output; 91, 169 and 0 at `50bba18b`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

Earlier heads:

At `ad35a5b997ab53a960d1d4f13f6eb0d6eb5cdee1`, 2026-12-09T12:59Z, each command run in this container:
- `python3 -I tools/audit/seat/corpus_mirror.py --self-test`: `corpus_mirror self-test: ok (with mutants)`, rc 0, 169 `ok` lines and 0 `FAIL` lines. A first draft that imported the helper through `Path(__file__).parents[3]` read `FAIL` on every mutant, because each mutant runs from a temporary directory; the runner's copy of the helper repairs that.
- `python3 -I tools/pr/ci_predict.py --self-test`: `ci_predict self-test: 0 failed` (at `6f81ba5c` CI's job 148270908074 printed `5 failed`).
- `bash tools/pr/prepr.sh --self-test`: `607 passed, 0 failed`, rc 0 (at `6f81ba5c` CI printed `605 passed, 2 failed`, the two being the raw-git null control).

Figures for the authored code head:

Measured against `tvofi/heatpump_optimizer` with this container's token, one serial stream, the shared floor (`FLOOR_SHARED`), 2026-12-09:
- after (head), all of S2..S5: `python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3` then `... cost --private-root <dir>`: rc 0, pass 1 complete, 95 s wall-clock, calls per bucket core 55, graphql 3.
- before (base `2d1d24a48c`, its default 30-day window), the same two commands: stopped by the container's 1800 s background limit, pass 1 `running`, 1799 s from start to the last cursor write, core 1279. All of them were pages of S2's force-push activity list (1279 pages, `done: false`) after the full fetch of heads, tags and pull refs (a 736 MB bare mirror); S3, S4 and S5 were never reached. So the base run is a lower bound: at least 1279 calls and 1799 s, against the head's 58 calls and 95 s for every source.
- base S4 alone (for the null control): `python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 --only S4` at the base, rc 0, 61 s, `cost` prints core 41.
- head manifest units: S2 `main` 1/1; S3 `issues` 81/81 open items, `item batches` 3 (GraphQL refused here); S4 `releases` 198, `release assets` 45/45, `labels` 126.
  - Instrument: `python3 -I tools/audit/seat/corpus_mirror.py cost --private-root <dir>`.
  - Enumerator for the open items: `gh api 'repos/tvofi/heatpump_optimizer/issues?state=open&per_page=100' --jq length`.
- `python3 tests/structure.py` at `cee85aae5c`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff 2d1d24a48c...`: `MODE: SCOPED -- 1 script(s) run, 39 scoped out` (`tests/entities.py`), run green with `PYTHONPATH=tests/hastub`.

## Red checks

Run 48293275335 at `6f81ba5c5d47eb8767208db34544db420b16971b`. Every red there came from this branch's `c4250f385c`, not from main; this repair's commit clears all three:
- `governance / wave-script` (job 148270908169), step "Refuse two readers of one concept that disagree": `UNREGISTERED "\([^)]*\)" in tests/doc_claims.py, tools/audit/seat/corpus_mirror.py`. Cheaper detector: the same two commands run locally in about 9 s. `tools/pr/prepr.sh` deliberately leaves the agreement lane out, because it reads the branch's own merge-subject history (the comment at its agreement note). So no new detector is owed: the existing command is the detector, and adding it to prepr is what that note refuses. Carry: dismissed: the local detector exists and prepr's exclusion of it is recorded in prepr.sh
- `governance / instrument-self-tests` (job 148270908074), steps "Refuse a throwaway git repository built without the shared helper", "Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal" and "Show the pre-PR self-check refusing its own fixtures". The first step refused the two raw `git init` sites. The other two build a fixture from this tree and read its raw-git and agreement state, so they fail with it, and they pass at the repaired head (Figures). Cheaper detector: `prepr.sh`'s `throwaway_line` already runs `tests/throwaway_git.py --check` (under 1 s) on the committed tree. It exists, so none is owed. Whether a prepr run at `c4250f385c` printed its refusal is not established here. Carry: dismissed: the detector exists in prepr.sh's throwaway_line
- `gate`: the aggregate of the two jobs above. No detector of its own.
- `tests / nightly-status`: main's scheduled nightly red (run 48199695425), which is not required and is owned by #4183.

## Forward-carry

none

## Friction

fixer-continuation: contradiction: the start-up fetch at 00:32Z found no handoff-wip/r11-dx0-mirror-current, then the predecessor seat, still running, pushed a0273fa7d0 at 00:35Z and c44a1f2ea9 at 00:43Z; two seats built one topic and this seat's fast-forward was refused twice (merged both, never forced; reported on the comms ref at 00:46Z). Carry: dismissed: a dispatch event, reported to the orchestrator on the comms ref
cloud-graphql: cost: the agent proxy refuses GraphQL and the three alert endpoints (HTTP 403 at both ends), so a corpus measured in a cloud seat holds no S3 batch or alert content and only the owner's own launch reads them. Carry: dismissed: an environment limit of the cloud seat, not of the mirror

## Approval

Pending. `dev/governance/dimensions/DX0.md` is policy: this merges only on the owner's approving review at its head. The brief names mandate 6893738184 (comment on #3394, scope all, until 2026-12-15T12:00Z) as covering the edit; no approval is recorded at this head.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



