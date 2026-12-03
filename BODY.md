R11-INSTR-prepr-once: one tree-keyed prepr receipt. prepr.sh writes it, its own `receipt_cover` reads it, and body_push.sh and app_push.sh publish it. Also the pusher edges from the approved design (design/R11-INSTR-prepr-once at 55e771a12540, revision 4). Serial position: the orchestrator's ruling on handoff-wip 79e4e52d. This group starts from current main, where R11-RECUT-prepr-receipt (#4035) has landed.

What moved:
- **tools/pr/prepr_receipt.py**, new. It owns the receipt.
  - A receipt is a parentless commit over the empty tree, carrying `Prepr-key`, `Prepr-lanes`, `Prepr-run` and `Prepr-wall-s` trailers.
  - Its ref is `refs/prepr-receipts/<tree>-<lanes>-<commit>`, in the clone's shared ref store.
  - Subcommands:
    - `write`.
    - `cover`: rc 0 covered, rc 1 for uncovered paths U = {p : H[p] ≠ T[p] and H[p] ≠ M[p]} minus the PR's own delivery row, rc 2 none.
    - `publish`: the covering receipt, local or new, when origin's listing lacks one at its tree.
    - `push`: atomic. A refused receipt is re-pushed bare, so it costs the receipt and never the branch.
  - The legacy `Prepr:` trailer on handoff-body/<topic> stays a cover source only.
- **tools/pr/prepr.sh**:
  - `receipt_cover` runs before step 1b0. Covered sets the in-shell `PREPR_SKIP_CODE` to the tree, so it takes the existing reuse path. Uncovered narrows 3h's `selftest_owed` input to U.
  - `receipt_ref_write` records a passing run whose code lane ran, scoped runs included.
  - The ancestry cache ages in whole seconds (`file_age_s`), and TTL 0 is an explicit no-cache branch.
- **tools/pr/app_push.sh**: `reuse_verdict` is deleted, so one coverage reader is left. `--reuse` is kept as a flag. The App's push goes through `prepr_receipt.py push`, and the PR's row reaches prepr as `PREPR_RECEIPT_ROW`.
- **tools/audit/seat/body_push.sh**: the body push carries the fixer's receipt (`prepr_receipt.py push`, marked `mut:publish`).
- **tools/audit/seat/pr_args.sh** and the seat pushers:
  - `merge_main_with_drivers` installs the claim-file and ledger drivers before each of the seven production merges of main. These are open_pr, update_pr ×2, handoff_push ×3 and remerge_main.
  - `pr_opened_by_run` gates open_pr's timeout close.
  - `pr_reopen_ok` refuses a diverged re-open before minting.
  - `pr_update_branch_ok` and `pr_not_merged` make update_pr refuse a `handoff/` argument (the usage now says so) and a merged PR.
  - remerge_main leaves its worktree on `-B "$BR"`, the shape app_push.sh accepts.
  - The pusher census drops body_push.sh, which no longer names app_push.sh, and dispositions prepr_receipt.py.
- **tools/audit/seat/prune_refs.py**: a `--prepr-receipts` family. It deletes a receipt whose tree is in no live head's first 64 commits past main and which is older than 24 h. Legacy two-part names are deleted by age alone. Deletes are leased and chunked, with no archive tag.
- **dev/audit/rca/open_prepr_receipts.py**: reads the receipt refs too.
- **tools/audit/seat/ref_privacy.py**: registers prepr_receipt.py as guarded. A receipt's ref and message pass `ref_privacy.refusal` before they ride a push.
- **.github/workflows/governance.yml**: runs the module's self-test.

Alternatives, and why each lost:
- Publishing only this run's new receipt. A covered run would add nothing, so the fixer's receipt would never reach origin from a second clone (the design's verdict 1e799d945e). Row (h2) pins this.
- Keeping `reuse_verdict` beside `cover`. That is two coverage readers that disagree on a conflict resolution.
- A separate receipt push after the branch push. That is a second push per pusher, and the receipt could land for a refused branch.

## Head

`235009868045930068b485d55b97bc7dc1f461f0`. Measured against origin/main 69c36b44489d at 2026-12-03T15:16Z.

## Mutation proof

Each fix line was deleted or neutralised, the instrument's self-test was run, and the named rows went red. Each line was then restored.
- `prepr_receipt.py` `mut:listed` (the listed-already skip). Red: `(p3) a listed receipt adds no refspec`.
- `prepr_receipt.py` `mut:bare` (the bare re-push). Red: `(p4) a refused receipt costs the receipt, not the push` and `(p4) ... the branch landed`.
- `prepr.sh` `mut:covered` (the line that turns a covered RECEIPT into the code-lane skip). Red in `prepr.sh --self-test`: `(a, receipt) a receipt ref at HEAD's tree covers the code lane` (got 150, wanted 101).
- `body_push.sh` `mut:publish` (a plain push). The self-test's own mutant row `MUTANT mut:publish` shows no receipt reaching origin, so `(h1)` would fail.
- pr_args.sh mutant rows, each of which turns its fix row red:
  - `opown`: closes a foreign PR. Rows `prauthor`, `prref`, `prfork` and `prold`.
  - `ownpr`.
  - `reopen`.
  - `updhandoff`.
  - `updusage`.
  - `updmerged`.
  - `mdinstall`: open_pr, update_pr and remerge_main. handoff_push's runs through its `MUT=` hook.
- remerge_main's `-B`: reverted by sed to the detached reset, it leaves the worktree detached.
- `prune_refs.py`: with the live-tree predicate removed, 5 `receipts:` rows go red. With the age predicate removed, 5 rows go red.
- `open_prepr_receipts.py`: dropping the code-lane test turns its null control red.

## Unpinned sites

`mutant_run.py --diff <merge-base>...HEAD --path <file> --cmd "<its own self-test>" --max-mutants 40 --report-only --in-place` was run per file. The first prepr run drew 40 mutants of prune_refs.py under prepr_receipt.py's self-test alone, and all 40 survived. Re-run under each file's own self-test, they left the survivors below. Each is an equivalent mutant; the rest are killed by the rows added in the self-test commit.
- tools/pr/prepr_receipt.py:63 CONST_SWAP: `git for-each-ref` exits 0 even with no match, so check=True never raises.
- tools/pr/prepr_receipt.py:68 CONST_SWAP: `git log -1` on an object it can read exits 0, so check=True never raises.
- tools/pr/prepr_receipt.py:90 GUARD_OFF: an empty topic fetches `refs/heads/handoff-body/`, which fails and takes the same `{}` return.
- tools/pr/prepr_receipt.py:91 RETURN_DEL: same as line 90.
- tools/pr/prepr_receipt.py:94 RETURN_DEL: after a failed fetch, the FETCH_HEAD read (check=False) yields no trailer, so the result is the same `{}`.
- tools/pr/prepr_receipt.py:95 CONST_SWAP: FETCH_HEAD is a valid commit after a successful fetch, so check=True never raises.
- tools/pr/prepr_receipt.py:109 CONST_SWAP: `git log head ^base` cannot fail, since base is a merge base of head or head itself.
- tools/audit/seat/prune_refs.py:138 CONST_SWAP: the sys.path insert position does not matter, since no other `prepr_receipt` module shadows it.
- tools/audit/seat/prune_refs.py:598 CONST_SWAP: `split()[:3]` on a two-field ls-remote line equals `[:2]`.
- tools/audit/seat/prune_refs.py:607 CONST_SWAP: the slice `[i:i+101]` differs only past 100 missing commits, and then fetches overlapping shas with the same outcome.
- tools/audit/seat/prune_refs.py:975 CALL_DEL: self-test plumbing; the throwaway_git import resolves without it.
- tools/audit/seat/prune_refs.py:975 CONST_SWAP: self-test plumbing; the insert position does not matter.
- tools/audit/seat/prune_refs.py:985 GUARD_OFF: the self-test's fixture helper raises only on a broken fixture, which later rows also catch.

## Null control

- The brief's null control is `prepr_receipt.py --self-test` row (e). A head one byte of production code past the receipt is `uncovered` and names `src/y.py`, so the code lane runs. The same head without that byte is covered.
- (h2), the design verdict's row: clone A's push publishes the receipt that covered a merge of main past T. Clone B, holding no receipt, is then covered from origin's copy. Revision 3's rule (publish only a new receipt) adds no refspec there.
- (b): before any publish, the second clone reads `RECEIPT: none: no-receipt`.
- (f): a receipt without the code lane covers nothing (`code-lane-absent`).
- (g): with no receipt anywhere the result is `none`.
- `prepr.sh` `(a, receipt)`: with the ref deleted, `receipt_cover` prints `RECEIPT: none: no-receipt rc=2`.

## Figures

- `python3 tools/pr/prepr_receipt.py --self-test`: 49 checks, 0 failed at the head.
- `bash tools/pr/prepr.sh --self-test`: 580 passed, 0 failed at the head; on the `mut:covered` mutant, 558 passed, 22 failed (the 21 others are fixture rows that clone the tree's committed diff, green at the head).
- `bash tools/pr/app_push.sh --self-test`: 220 checks, 0 failed. At main it is 237. The 17 deleted rows drove the deleted `reuse_verdict`, and their cases are now `prepr_receipt.py` rows (a)–(h), (p1)–(p5) and (h2).
- `bash tools/audit/seat/body_push.sh --self-test`: 63 checks, 0 failed.
- `bash tools/audit/seat/pr_args.sh --self-test`: 291 checks, 0 failed.
- `bash tools/audit/seat/handoff_push.sh --self-test`: 9 checks, 0 failed.
- `python3 tools/audit/seat/prune_refs.py --self-test`: 97 checks pass.
- `python3 -I dev/audit/rca/open_prepr_receipts.py --self-test`: PASS.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff <merge-base>`: `Architecture score: dS +0.0000 NULL`. The archscore metrics read the package and no tools/ file.
- `python3 tests/closure.py select --diff <merge-base>`: `MODE: SCOPED -- 1 script(s) run`. That script is tests/doc_claims.py, and it passes 449 checks. The run_always lanes closure.py selftest, layout.py, harness_headers.py and env_drift.py --claims-only pass.
- `tools/pr/prepr.sh` was run at this head with `PREPR_SKIP_CLOSURES=1`, in 6077 s. Every code-lane step passed:
  - self-test 580/0;
  - field coverage;
  - policy_lint;
  - brief_lint;
  - agreement lane;
  - temp paths;
  - ref privacy;
  - machinery ratchet;
  - merged structure.

  Two steps refused:
  - ci predict, on the three Forward-carry items of an earlier body, which this body moves to `## Figures`;
  - diff mutants, where `MUTANT_CMD` joined two self-tests with `&&` (shlex-split, so the baseline exited 2). The per-file mutant runs under `## Unpinned sites` are that measurement.

  The final run is `PREPR_SKIP_CODE=1`: the delta since that run is this body alone, the text-only case of fixer.md step 5.
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted`. Its first run at 46432d58 predicted four reds; each was repaired in 9e842a38/d4189e4b:
  - a ref-privacy push site, now guarded and registered;
  - an unwired self-test, now in governance.yml;
  - an unregistered regex in three files, now one owner imported by the other two;
  - a host path in a test literal.
- The receipt namespace on origin: `git ls-remote origin 'refs/prepr-receipts/*' | wc -l` gives 540.
  - `grep -cE '<40hex>-[a-z]+(\.[a-z]+)*-<40hex>$'` over that listing gives 0. No prototype ref is a candidate.
  - The two-part pattern `<40hex>-[a-z+]+$` gives 540. This is the null control: the listing is read.
- Prepr wall time per push, from the receipts. Before: 0 of the 539 fetched prototype receipts carry a wall-time trailer, while 539 of 539 carry `Prepr-run`, so the read is live. The count came from `git log -1 --format='%(trailers:key=Prepr-wall-s,valueonly)'` over each fetched ref. After: each receipt this code writes carries `Prepr-wall-s`, and this head's own run's receipt line is below. A per-caller distribution needs pushes made after this lands.
- The share of first pushes whose CI is green: not measured in this pass. It needs a population of first pushes opened under the receipt, which does not exist before the merge. It is left as a residual, named here.
- Carry 0, the cost of a repeated prepr: the 809 ledger minutes are the triage's figure and were not re-derived. The mechanism removing the repeat is the receipt cover; prepr_receipt.py rows (a), (b), (c), (d) and (h2) are the cases a re-run took before. Per-push wall time is read from `Prepr-wall-s` once receipts reach origin; 0 of the 539 prototype receipts carry one (above).
- Carry 1, the receipt prototype: it lost the receipt on a conflict resolution, on a body pushed from a second clone, and when the opener's worktree was not the fixer's. Here the tree key and the shared ref store answer each:
  - row (c): U is the resolved path alone;
  - rows (b) and (h2): a second clone is covered from origin's copy;
  - prepr.sh's `(a, receipt)`: the ref store is per clone, not per worktree.

  The prototype's 540 two-part names are never candidates (0 parse).
- Carry 2, re-measured at this base with GNU find 4.9.0:
  - `find <file written this second> -mmin -0` matches nothing, so TTL 0 already missed and its same-second red does not reproduce here. Dismissed with that number.
  - TTL 30 became `-mmin -0` and also kept nothing. The new `prepr.sh --self-test` row "a bound under a minute keeps a read made seconds ago" pins the whole-second age: `lreds 30` after a warm read gives 1 call, not 520.
  - At main the self-test already exports `PREPR_NO_ALERTS=1` and a temp `HPO_STATE_DIR` at its entry, and `selftest_owed` already gates 3h (rows "a change to none of them owes nothing"). Dismissed: built at main.
- Left unbuilt in this group, as dispositions the approved design already recorded:
  - The raise body's architecture score at two heads, and a body naming the previous tip: "dismissed: locate before building".
  - The dead-holder branch lock: "dismissed: not re-measured here".
  - The first-push green-CI share: a measurement that only exists once receipts are on origin.
- Carry 3:
  - An opener's timeout closing a foreign PR, a merged-PR update, a `handoff/` argument, a driverless merge of main, and remerge's detached worktree are built here (pr_args.sh rows above).
  - The raise body's architecture score at two heads, and a body naming the previous tip: not located in this pass. The design's note dismisses both until they are located.
  - The dead-holder branch lock (Carry 2): not re-measured. The design's note dismisses it.

## Red checks

none

## Forward-carry

none

## Friction

none
