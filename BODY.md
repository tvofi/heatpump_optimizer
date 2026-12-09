The DX0 corpus mirror reads the repository's present published state only (owner order, tvofi 2026-12-09, amended ~00:15Z: main only, open issues and pull requests only). `WINDOW_DAYS` and the `--since`/`--full` flags of both `corpus_mirror.py run` and `owner_only.py launch` are removed, not kept as a mode.

- **S2**: one `git fetch --depth=1` of `refs/heads/main` into `corpus/git`, then `git gc -q --prune=now`, so an earlier pass's tip keeps no object in the kept bare mirror; no `ls-remote`, no other ref, no force-push activity list, no fetch by SHA. A failed prune is a not_reached line of the source.
- **S3**: `issues?state=open` (open issues and pull requests), then one GraphQL query per `GRAPHQL_BATCH` open items asking each item's comments, reviews and review-thread comments with their bodies as they read now. The query no longer asks `userContentEdits`, `timelineItems` or `statusCheckRollup`. The issue-events, issue-comment, review-comment and commit-comment lists are gone. A row the list serves that is not `open` is dropped client-side. Every new pass asks every batch again, because GraphQL serves no ETag and the present state is what the last pass read.
- **S4**: every present release and each asset under the size cap (a `.zip` asset is extracted through `safe_extract`, so the archive refusals keep a live caller now that S5 is gone); the site crawl; the alert lists asked `state=open`; labels and milestones (moved from S3); the wiki fetched `--depth=1` at its `HEAD`, then pruned as S2 is. A release asset no longer listed (its release deleted) is dropped from the kept answers, with its file or extracted directory under `corpus/assets/`, so the `release assets` denominator counts the listed assets only.
- **S5**: nothing; it writes its one line.
- Each source writes exactly one `current state:` not_reached line naming what the scope leaves out and its enumerator.
- **Old cursors**: a cursor without `scope: current state` (written under the window, or before it) resumes nothing. The run clears the corpus that scope stored, starts a new pass and prints one line saying so.
- **Pages**: a new pass resets each list's stored page count, so an open list that shrank counts no page past its end.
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

`cee85aae5cab4becb77fe9263001966b04c211ae`, on `origin/main` `11409a606b93b5972910688360c0a1b252dcc870`, measured 2026-12-09T08:59Z. It is `d6a361f9ab` plus two commits (no merge: `git merge-tree --write-tree origin/main HEAD` reports no conflict). The live-figure runs below were taken at `dc360d9a1e` on `origin/main` `2d1d24a48c`, 2026-12-09T00:48Z-01:16Z, and were not re-taken: this delta adds a `git gc` after each depth-1 fetch and a drop of unlisted assets, and changes no API call.

## Mutation proof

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

none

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

