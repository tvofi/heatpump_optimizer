# Design: R11-INSTR-prepr-once (size L), revision 4: the re-cut

Base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 (origin/main); every line cited below was re-read there.
This is the re-cut that design-review.md ("Three notes at most") asks for after a third revise: verdict
1e799d945e (`revise 3e9555a701 architecture-unsound`). Its one point is answered in §2 "Publishing" and
§5 rows (h1)/(h2). Its carry e7a1c5b9 and the earlier carries a1c4e7d0, b2d5f8e1, c3e9a2f4 and d4f0b3a5
are in "Notes for the fixer". Everything else is revision 3 (3e9555a701), which the verdict re-checked and
let stand, cut to the minimum. Neither predecessor has a handoff head. R11-RECUT-prepr-receipt has only
handoff-wip 2bfaf2380b (body_push.sh's two trailer arms). R11-CARRY-PREDICT has only handoff-wip
6fb5384b11 (no prepr.sh line). Re-read both merged diffs before dispatch (designer.md step 9).

## 1. Owning seam

**Owner: tools/pr/prepr.sh**, with the receipt logic in one new receipt module beside it under tools/pr/.
The module is Python with its own self-test; the fixer names it and classifies it in a measured closure or
`INERT`. The module alone answers two questions: what a receipt covers at a head (`cover`), and which
receipt refspec a push carries (`publish`).

**Callers only.** Two pushers call `publish`:
- tools/audit/seat/body_push.sh: its `Prepr:` trailer becomes one input of `cover`.
- tools/pr/app_push.sh: it stops judging coverage.

open_pr.sh, update_pr.sh, remerge_main.sh, handoff_push.sh, and tick_loop.sh (through cloud_relay.sh →
update_pr.sh) reach prepr only through app_push.sh. Three readers judge coverage today:
- `reuse_verdict` (app_push.sh:270);
- the code half of `row_only_verdict` (:231) and `recarry_verdict` (:196);
- `prepr_trailer` (body_push.sh:108).

After this group, one reader remains. tests/seam_map.json maps coordinator methods only, so ownership
follows fixer.md step 17.

**Secondary owners, each already owning its concern:** tools/audit/seat/pr_args.sh (pusher-edge predicates,
the merge-of-main helper) and tools/audit/seat/prune_refs.py (the receipt namespace's lifecycle).

## 2. Shape

**Receipt.** prepr.sh writes one on every passing run, scoped runs included. It is a commit R with an empty
tree and the trailers `Prepr-key` (HEAD^{tree} at run start, over a clean tree), `Prepr-lanes`, `Prepr-run`
(caller, base, main tip, start time) and `Prepr-wall-s`. **The local copy is a local ref**
`refs/prepr-receipts/<T>-<lanes>-<R>` in the clone's shared ref store. Every worktree of the clone therefore
sees it, and gc keeps R. The fixer's receipt and the worktree that handoff_push.sh adds (handoff_push.sh:187)
share no git dir, so today's per-worktree file (`receipt_file`, prepr.sh:1733) never reaches that worktree.
That file is still written, but only for the legacy trailer. prepr.sh never pushes.

**Publishing (verdict 1e799d945e, point 1).** The rule is **"publish the receipt that covered, local or new,
when origin's listing lacks it"**. Revision 3's rule was "this run's receipt, if new"; that rule is dropped.
`publish(H)` reads the listing `cover` already took, or takes one `ls-remote`. It prints the refspec
`refs/prepr-receipts/<n>:refs/prepr-receipts/<n>` for a local receipt at H^{tree}, chosen as follows:
- it covers the lanes this push relies on;
- origin lists no ref at that tree with those lanes;
- if none qualifies, `publish` prints nothing.

The receipt that publishes can be this run's receipt, or an earlier run's receipt that `cover` used to
cover this run.

**The fixer's receipt travels on the fixer's own push: body_push.sh:287** (`git push -q origin
"$C:refs/heads/$REF"`). That push runs in the clone where prepr.sh ran (fixer.md step 6: "the body to the
orphan `handoff-body/<topic>` by `seat/body_push.sh`"), so it is the one push guaranteed to see R. It
becomes `git push -q --atomic origin "$C:refs/heads/$REF" <publish of the code head>`.

**Every later pusher publishes through app_push.sh:633.** These are opener, update, relay, remerge and
handoff_push.sh's `push_app` (:121, :184, :204). The push at :633 adds `publish(head)` the same way. A pusher
in a second clone holds no local receipt for the fixer's tree, prints nothing to publish, and is covered by
origin's copy. body_patch.sh is no publisher: it only PATCHes a body and makes no git push.

**The receipt is lost, never the push.** If the atomic push is refused and a re-push without the refspec
succeeds, the pusher prints `RECEIPT: not published: <git's reason>` and continues. A refusal of the bare
re-push belongs to the branch: body_push.sh exits as today, and app_push.sh dies at :633. A ref name is
unique per receipt, so a publish only creates a ref, and no publish can be refused as non-fast-forward.
Revision 3's spike measured this (git 2.43.0, bare repo): two distinct receipts at one tree return rc 0, a
re-send of the same receipt returns rc 0, and a hook-refused refspec returns rc 1 with the bare re-push
then returning rc 0. Names stay flat: 0 of the 498 refs that
`git ls-remote origin 'refs/prepr-receipts/*'` lists at this base carry a `/` after the prefix. All 498 were
written by the out-of-tree prototype, and none is keyed by a tree (revision 3 §2), so none is a candidate.

**Reader: `cover(H)`**, called at prepr's start, before step 1b0.
1. Candidates, in this order:
   - local receipt refs;
   - origin's receipts for each T among the trees of `BASE..H` (all parents, nearest first, at most 64),
     taken from **one** `git ls-remote origin 'refs/prepr-receipts/*'` and filtered locally;
   - the legacy `Prepr: <sha> <tree>` trailer on handoff-body/<topic>, as a source only.
2. Take the nearest T whose lanes include the code lane. Compute U = { p : H[p] ≠ T[p] and H[p] ≠ M[p] }:
   - M is `merge-base(H, origin/main)` on origin/main's first-parent chain;
   - the PR's own `ROW_DIR/<n>.md` is left out of U.
3. If U is empty, the code lane is covered. Otherwise the code lane runs, and step 3h runs only when
   `selftest_owed` (prepr.sh:1838, gating 3h at :4747) matches U. Callers keep `PREPR_SKIP_CLOSURES=1`.
   `merged_steps`, body, contract and carry checks run on every push.
4. `cover` prints one line: `RECEIPT: covered by <T12> (<caller>, <lanes>)`, or
   `RECEIPT: uncovered <n> path(s): <first 3>`, or `RECEIPT: none: <why>`. `<why>` is one of no-receipt,
   not-ancestor, main-off-chain or code-lane-absent.

The receipt carries the owner's ruling (RULINGS.md, 2026-11-04): "a fixer's run is not repeated at the
opening". With no receipt, U is the PR's own diff, which is fixer.md step 5's scoped prepr. **The refused
R11-OPENER-SCOPED-PREPR shape**, a blanket `PREPR_SKIP_CODE` at the opener, is not reintroduced: no caller
sets it. `--reuse`, `--row-only` and `--recarry` keep their flags but stop reading `Prepr:` for coverage.

```
fixer clone:  prepr.sh ─pass─► R + local ref ─► body_push.sh:287 --atomic [+publish] ─► origin refs/prepr-receipts/<T>-<lanes>-<R>
any clone:    open/update/relay/remerge/handoff_push ─► app_push ─► prepr.sh cover(H) ─one ls-remote─► U ─► code lane iff U≠∅
                                                         └─ :633 --atomic [+publish: covering receipt, local or new, if unlisted]; refused ─► bare re-push
closeout:     prune_refs.py ─► delete receipt refs whose <T> is no live tree and older than 24 h
```

**Invariants.**
- (i) A receipt never covers a path it did not measure.
- (ii) A receipt without the code lane covers no code.
- (iii) A receipt is written only on rc=0, over a clean tree and an unmoved HEAD (`receipt_write`, prepr.sh:1750).
- (iv) No pusher takes the closures lane.
- (v) A deleted or unpublished receipt costs one re-run of the code lane, never a wrong skip.
- (vi) A receipt ref is only ever created. A publish can cost the receipt, never the branch push.
- (vii) **A covering receipt that origin lacks is published by the first push that holds it.**

**Lifecycle, self-test, edges.** All three are kept from revision 3 §2, which the verdict re-checked.
- **Prune.** prune_refs.py gains a `prepr-receipts` family, in the style of `DELETE_CI_PROBE` at :141. It
  deletes a receipt when both hold: its `<T>` is no tree in the first 64 commits of `origin/main..R`, R
  ranging over open PR heads and the `fix/*`, `handoff/*`, `handoff-wip/*` heads; and the receipt is over
  24 h old. Deletes are leased and chunked as at :74-82, with no archive tag.
- **Self-test hermetic.** These are set at `--self-test` entry: `HPO_STATE_DIR`, `PREPR_GH`,
  `PREPR_NO_ALERTS`, the receipt store and the receipt refs, all inside the tmp root. The ancestry cache
  age moves from `find -mmin` (:1463) to whole seconds, and TTL 0 becomes an explicit no-cache branch.
- **Pusher edges are predicates in pr_args.sh.**
  - Close only a PR this run opened: head ref, origin repo, App author and creation time are tested before
    `gh pr close`, open_pr.sh:86.
  - A diverged re-open is refused before minting.
  - update_pr.sh refuses a merged PR and a `handoff/` argument, naming the `fix/` branch.
  - One merge-of-main helper runs `tests/env_drift.py --install-merge-driver` and
    `tools/merge/ledger_merge.py --install`, then merges. It serves the six sites: open_pr.sh:149,
    handoff_push.sh:176 and :193, remerge_main.sh:52, update_pr.sh:81 and :90.
  - One worktree predicate: remerge_main.sh checks out `-B $BR`, so app_push.sh:587-592 accepts what
    remerge accepted.

## 3. Alternatives, and why each lost

- *Publish only this run's new receipt (revision 3)*: a covered run adds nothing. The fixer's receipt then
  reaches origin only if a later pusher in the same clone runs, which fixer.md step 6 does not guarantee.
  This is the verdict's point.
- *Publish only from app_push.sh, via handoff_push.sh*: handoff_push.sh opens the PR and may run in another
  clone (its own worktree at :187). body_push.sh:287 is the fixer's only push that is guaranteed to run in
  the fixer's clone.
- *Keep the per-worktree git-dir file as the local store*: invisible from handoff_push.sh's worktree, and R
  stays unreferenced, so gc removes it.
- *Key by commit sha (today)*: lost on a clean merge, in a second clone and on a resolution.
- *Fixed name, skip-if-listed or forced*: two pushers race between the listing and the push, and a forced
  update overwrites the other run's `Prepr-wall-s` (revision 3 §3).
- *Receipt pushed separately after the branch*: a second push per pusher, and the receipt can land for a
  refused branch.
- *git notes*: one shared ref, non-fast-forward under concurrency.
- *Blanket `PREPR_SKIP_CODE` at the opener*: the refused shape.

## 4. Sibling sites (enumerators)

- Coverage and receipt readers:
  `git grep -n -E 'app_push\.sh"? .*(--reuse|--row-only|--recarry)|PREPR_SKIP_CODE=|hpo-prepr-receipt|trailers:key=Prepr' -- tools .claude ':!*.md'`.
  dev/audit/rca/open_prepr_receipts.py (:34) is extended to `refs/prepr-receipts/*`.
- Pushes that can carry a receipt, over every pusher the brief names:
  `git grep -n -E ' push (-q )?(origin|"https)' -- tools/pr/app_push.sh tools/audit/seat/{body_push,handoff_push,open_pr,update_pr,remerge_main,body_patch,cloud_relay,tick_loop}.sh`.
  In scope are body_push.sh:287 and app_push.sh:631, the push whose refusal dies at :633. Out of scope:
  - body_push.sh:143/151: kept-body bookkeeping, where the code head is unknown;
  - body_push.sh:34 and app_push.sh:1096-1442: self-test fixtures.

  No other named pusher pushes directly.
- Merges of main: `git grep -n -E 'merge( -q)? --no-edit( -q)? (origin/main|\$C|"\$CODE")' -- tools/audit/seat tools/pr ':!*.md'`.
  Six production sites (§2). The fixtures are out of scope: pr_args.sh:1587, app_push.sh:1115/1119/1401/1437
  and bus.sh:1814.
- Receipt namespace: `git grep -n 'prepr-receipts' -- tools ':!*.md'` prints nothing at the base.

## 5. Evidence plan

- **Failing tests first**, each in its instrument's own `--self-test`.
  - **`cover`** (prepr.sh / receipt module): (a) H == T; (b) a clean merge of main past T, from a second
    clone; (c) a conflict resolution, where U is the resolved paths; (d) row-only; (e) one byte of production
    code past T; (f) a receipt without the code lane; (g) no receipt; (h) a two-part legacy name, skipped.
  - **Publishing, against a bare fixture remote:**
    - **(h1)** Clone A runs prepr.sh, then body_push.sh. Clone B runs update_pr.sh at the same head. B prints
      `RECEIPT: covered by` and does not run the code lane.
    - **(h2)** This is the verdict's row. Clone A runs prepr.sh, then handoff_push.sh → app_push.sh with
      `cover` covered by A's local receipt. Clone B runs update_pr.sh at the same head. B prints
      `RECEIPT: covered by` and does not run the code lane.
    - (p2) A second push at the same tree with a distinct R succeeds.
    - (p3) A push at a tree already listed with those lanes adds no refspec.
    - (p4) A hook refuses `refs/prepr-receipts/*`: the branch lands, `RECEIPT: not published` is printed and
      rc is 0, in both body_push.sh and app_push.sh.
    - (p5) A hook refuses the branch: rc is non-zero.
  - Each merge site, the prune and each pusher edge: revision 3 §5's rows, unchanged.
- **Null controls.**
  - The brief's: arm (e) runs the code lane both with the fix and reverted.
  - **(h2) fails under revision 3's rule**, where a covered run adds no refspec.
  - **(h1) fails** with the receipt refspec removed from body_push.sh:287.
  - Both fail with the local store moved back to the per-worktree file.
  - (p4) fails with the bare re-push removed.
  - The merge rows fail with the installer call removed.
- **Finder harnesses** are as revision 3 §5 records them. Carry 1 (receipt lost) is app_push.sh's real-git
  rows at :1409-1432 plus (h1)/(h2). Carries 0 and 2 (same-second, alerts) and Carry 3's foreign-close and
  merged-PR update have no finder harness (owner report), and their synthetic fixtures are named above.
- **Mutation targets:**
  - U's H[p] ≠ M[p] term, the code-lane test and the row exclusion;
  - `publish`'s "covering receipt, local" arm and its listed-already skip;
  - the refspec at body_push.sh:287 and the `-<R>` name suffix;
  - the bare re-push;
  - the close ownership test, the merged_at refusal and the helper's installer calls;
  - the prune's live-tree and age tests;
  - the self-test's TTL-0 branch.
- **Measure before and after**, at the fixer's base: prepr wall time per push, from `Prepr-wall-s` by
  caller; the share of first pushes with green CI; and the namespace size after one prune. The literals go
  only in `## Figures`. No goldens move, and neither claim file is touched.

## 6. Hot files and serial position

This group lands after R11-CARRY-PREDICT (prepr.sh) and R11-RECUT-prepr-receipt (app_push.sh,
body_push.sh), and rebases onto both. body_push.sh:287 is RECUT's file, so its refspec line lands after
RECUT's two trailer arms. update_pr.sh and tick_loop.sh belong to the deferred R11-CARRY-RELAY-P12: there
is no edge, and the second to land rebases. Open designs touching these files are listed in revision 3 §6;
none claims receipt coverage or publishing, so this is serial order, not a seam conflict.
Carry: R11-INSTR-prepr-once (decision: orchestrator, serial position). The removed `reuse_verdict` pays the
structure metrics first, and any raise is asked of the owner before the push.

## Notes for the fixer

- Parse a receipt ref name anchored on both 40-hex ends, or give the lane token an alphabet with no `-`. Test a lane list of two or more entries. Carry: R11-INSTR-prepr-once (item e7a1c5b9)
- Keep the legacy `Prepr:` trailer source in `cover` until an enumerator shows that no open PR's handoff-body carries one at your head. Do not drop it as a publisher shortcut: after this group, body_push.sh:287 publishes the receipt ref itself. Carry: R11-INSTR-prepr-once
- Confirm whether the seat credential that body_push.sh uses may create `refs/prepr-receipts/*` on origin, by row (p4) against the live rules or by asking the orchestrator. If it may not, the fixer's receipt publishes at the opener's app_push.sh:633 only when the opener shares the fixer's clone; report that as residual rather than widening a credential. Carry: R11-INSTR-prepr-once
- Earlier carries a1c4e7d0, b2d5f8e1, c3e9a2f4 and d4f0b3a5 stand as revision 3's §4/§6 and notes recorded them: the six merge sites, the prune owner, the serial position and the namespace bound. Carry: R11-INSTR-prepr-once
- bus.sh:1814 merges main into a carry fixture with no driver; confirm that the fixture holds no claim or ledger file. Carry: dismissed: self-test fixture only
- TTL 0's same-second red: on GNU find, `-mmin -0` already misses. Reproduce the red where it was reported, or dismiss it with the number. Carry: dismissed: re-measure at fixer base
- `selftest_owed` already gates 3h. Measure the carried "runs on a push that moved no tools/pr file". Carry: dismissed: built at main, re-measure
- The dead-holder branch-lock wait was not re-measured. Carry: dismissed: not re-measured here
- The raise body's architecture score at two heads, and a `## Head` naming the previous tip: locate where each is read before building. Carry: dismissed: locate before building
