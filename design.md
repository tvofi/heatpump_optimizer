# Design: R11-INSTR-prepr-once (size L), revision 3

Base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 (origin/main); every line cited below was re-read there.
Revision 2 was 69ca0a1ed4; this answers verdict 41def683c8 (`revise 69ca0a1ed4 architecture-unsound`),
its one point, in §2 "Publishing", §3, §5 and the mutation targets; its carry c3e9a2f4 in §6, d4f0b3a5
in §4. Revision 1 was ccaa1ac8f7 (verdict 801e5a5747, points 1-4, answered by revision 2 and kept).
Neither predecessor has a handoff head: R11-RECUT-prepr-receipt has only handoff-wip 2bfaf2380b
(body_push.sh's two trailer arms, 12 lines of prepr.sh), R11-CARRY-PREDICT only handoff-wip 6fb5384b11
(policy_lint.mjs, ci_predict.py; no prepr.sh line).
Re-read both merged diffs before dispatch (designer.md step 9).

## 1. Owning seam

**Owner: tools/pr/prepr.sh**, with the receipt logic in one new receipt module beside it under tools/pr/
(Python, its own self-test; the fixer names it and classifies it in a measured closure or `INERT`). It
writes the receipt and alone answers "what does a receipt cover at this head". Callers only:
tools/pr/app_push.sh (publishes the receipt, stops judging coverage); tools/audit/seat/body_push.sh (its
`Prepr:` trailer becomes one input of the same reader); open_pr.sh, update_pr.sh, remerge_main.sh,
body_patch.sh, handoff_push.sh, and tick_loop.sh through cloud_relay.sh → update_pr.sh, all of which reach
prepr only through app_push.sh. tests/seam_map.json maps coordinator methods only, so ownership follows
fixer.md step 17. Three readers judge coverage today: `reuse_verdict` (app_push.sh:270), the code half of
`row_only_verdict` (:231) and `recarry_verdict` (:196), and `prepr_trailer` (body_push.sh:108). One remains.
**Two secondary owners, each already the owner of its concern:** tools/audit/seat/pr_args.sh owns the
pusher-edge predicates and the merge-of-main helper (every merging pusher sources it); prune_refs.py owns
the lifecycle of the receipt namespace (§2, point 3).

## 2. Shape

**Receipt** (written by prepr.sh on every passing run, scoped included): key = HEAD^{tree} at run start
over a clean tree, content-addressed, so a second clone, a reproducing rebase and a cherry-pick find it.
It records the lanes run (code steps, closures ran or skipped, self-test ran or skipped), base and main tip,
wall seconds, caller (`fixer`, `open`, `update`, `recarry`, `relay`) and start time, as an unreferenced
commit with an empty tree and trailers `Prepr-key`/`Prepr-lanes`/`Prepr-run`/`Prepr-wall-s`. The git-dir
file `hpo-prepr-receipt` stays the local copy. **prepr.sh never pushes**; publishing is below.
Measured: origin holds 497 refs there at revision 2, 498 at revision 3 (`git ls-remote origin 'refs/prepr-receipts/*' | wc -l`),
all written by the out-of-tree prototype, whose `Prepr-key` is **not** a tree id (ref ff36fab333… names
`Prepr-code` b2d00de6c5, whose tree is b0c4f78c8b). So no legacy ref is a candidate under this key,
and the first prune deletes them all (below).

**Publishing (verdict 41def683c8, point 1).** The ref name is unique per receipt:
`refs/prepr-receipts/<tree>-<lanes>-<receipt>`, `<receipt>` the receipt commit's own id. A name then fixes
its value, so a publish only ever creates a ref, or re-sends one already there at the same commit (a no-op);
it never updates one, so no non-fast-forward exists to refuse. Each pusher (app_push.sh at :633, body_patch.sh,
handoff_push.sh) adds the refspec to the push it already makes, as the App, `--atomic`, **only when** the
listing `cover` already read (one `ls-remote`, step 1 below) holds no ref for `H^{tree}` whose lanes include
this run's; a run whose `cover` covered everything writes no receipt and adds nothing. prepr.sh makes that
decision from its own listing and records it in the git-dir receipt file, so the pusher reads origin no second time. **The receipt is lost,
never the push:** if the atomic push is refused and a re-push without the refspec succeeds, app_push.sh
prints `RECEIPT: not published: <git's reason>` and goes on; a refusal of the bare re-push is the branch's own
and dies at :633 as today. Measured in a scratch spike (bare repo, `git push --atomic`, git 2.43.0): the revision-2
fixed name refuses the second run's push (rc 1, non-fast-forward); the unique name accepts a second distinct
receipt (rc 0) and a re-send of the same one (rc 0); a server hook refusing `refs/prepr-receipts/*` refuses
the atomic push (rc 1) and the bare re-push lands the branch (rc 0). Names stay flat (no `/` after the
prefix; 0 of the 498 refs `git ls-remote origin 'refs/prepr-receipts/*'` lists at this revision carry one), so no directory/file ref conflict arises.
`cover` parses only `<40-hex>-<lanes>-<40-hex>`; a two-part legacy name is skipped, never misread.

**Reader (the only one): `cover(H)`**, at prepr's start, before step 1b0.
1. Candidates, in order: the local file; origin's receipts for T in the trees of `BASE..H` (all parents,
   nearest first, at most 64), read by **one** `git ls-remote origin 'refs/prepr-receipts/*'` filtered
   locally, never one pattern per tree (measured: the whole namespace at 497 refs in 0.34 s, 64 explicit
   patterns in 0.72 s), any ref of T matching (two receipts at one T and lanes are equivalent for coverage);
   and the legacy `Prepr: <sha> <tree>` trailer on handoff-body/<topic>, RECUT's arms
   included, as a source and not a judge. The read is bounded by the prune below; past 2000 refs `cover`
   prints one line naming prune_refs.py and still answers (a large listing costs time, never coverage).
2. For the nearest T whose lanes include the code lane: U = { p : H[p] ≠ T[p] and H[p] ≠ M[p] }, M =
   `merge-base(H, origin/main)` on origin/main's first-parent chain (today's arm, not widened), less the
   PR's own `ROW_DIR/<n>.md`.
3. U empty: the code lane is covered, no slot taken. Else the code lane runs, and step 3h only when
   `selftest_owed` (prepr.sh:1838, gating 3h at :4747) matches U. Closures unchanged (callers keep
   `PREPR_SKIP_CLOSURES=1`); `merged_steps`, body, contract and carry checks run on every push.
4. One line: `RECEIPT: covered by <T12> (<caller>, <lanes>) | uncovered <n> path(s): <first 3> | none: <why>`,
   `<why>` one of no-receipt, not-ancestor, main-off-chain, code-lane-absent (RECUT's names).

The owner's ruling (RULINGS.md, 2026-11-04: "a fixer's run is not repeated at the opening") carried by the
receipt. With no receipt U is the PR's own diff: fixer.md step 5's scoped prepr. **The refused
R11-OPENER-SCOPED-PREPR shape**, a blanket `PREPR_SKIP_CODE` at the opener, is not reintroduced: no caller
sets it; it stays an explicit override for the fixer and `hotfix_scope`. `--reuse`, `--row-only` and
`--recarry` keep their flags and body tests but no longer read `Prepr:` or compute merges for coverage.

```
fixer: prepr.sh ─ pass ─► receipt commit R (local) ─► body_push/handoff_push +refspec ─► origin refs/prepr-receipts/<T>-<lanes>-<R>
opener/update/relay/remerge ─► app_push ─► prepr.sh: cover(H) ─ one ls-remote ─► U ─► code lane iff U≠∅
                                         └─ push branch [+ this run's receipt, if new], --atomic; refused ─► bare re-push
closeout ─► prune_refs.py ─ receipt family ─► delete refs whose <T> is no live tree (no archive tag)
```

**Invariants.** (i) A receipt never covers a path it did not measure; outside T only main's own
first-parent content counts, today's trust. (ii) A receipt without the code lane covers no code. (iii) Written
only on rc=0, a clean tree, an unmoved HEAD (`receipt_write`, prepr.sh:1750). (iv) No pusher takes the
closures lane. (v) A deleted receipt costs one re-run of the code lane, never a wrong skip: absence is U =
the whole diff. (vi) A receipt ref is only ever created, never updated; a receipt's publish can cost the
receipt, never the branch push.

**Receipt lifecycle (point 3).** Owner: tools/audit/seat/prune_refs.py, which already deletes a family
without an archive tag (`ci-probe/*`, `DELETE_CI_PROBE`, prune_refs.py:141). It gains a `prepr-receipts`
family, listed by its own `ls-remote`, beside its heads read. A receipt ref is deleted when (a) its `<T>`
is the tree of no commit in `origin/main..R` for any R among open PR heads and origin's `fix/*`, `handoff/*`,
`handoff-wip/*` heads, at most 64 commits per R, the same bound `cover` reads; and (b) the receipt commit is
over 24 h old, so a receipt pushed with a branch whose PR is not yet open survives. Not archived: a receipt
is a cache, (v) above. Deletes are leased and chunked as prune_refs.py does now (:74-82). closeout.py already
runs it at round end; the fixer adds no second caller. Measured at the base: of the 496 distinct keys, 0 is the tree of any commit in
`origin/main..R` (first 64) over the 4 open PR heads and 973 `fix/`/`handoff/`/`handoff-wip/` heads (11098
trees), so the first run empties the namespace; the fixer re-measures at its base.

**Self-test, hermetic.** Set once at `--self-test` entry: `HPO_STATE_DIR`, `PREPR_GH`, `PREPR_NO_ALERTS`,
the git-dir receipt and the origin receipt refs, each inside the self-test's tmp root; a row wanting live
behaviour opts in. Today `PREPR_NO_ALERTS=1` and `PREPR_ANCESTRY_TTL_S=0` are exported at prepr.sh:2164-2165,
partway through. The ancestry cache age moves from `find -mmin "-$((ttl / 60))"` (:1463, minute-granular)
to whole seconds through `python3 -I` `os.stat`; TTL 0 becomes an explicit no-cache branch.

**Pusher edges, each a predicate in pr_args.sh:**
- *Close only what this run opened.* `op_close_unrowed` (open_pr.sh:70) closes the #N from p1.log with no
  ownership test (:86 `gh pr close`). It closes only when the API shows head.ref == $BR, head.repo == origin,
  the App as author, and creation after this run's start; otherwise it leaves the PR open and says why.
- *A diverged re-open is refused before minting*, naming the fix (update_pr.sh for an open PR; a new topic
  or a deleted stale branch for a closed one). Today the plain push dies after minting (app_push.sh:633).
- *update_pr.sh refuses a merged PR* before the worktree, from `pulls?state=all&head=`, naming number and
  merge commit. Today it finds no *open* PR and exits 1 (update_pr.sh:78-79). The usage line says the
  branch is `fix/<topic>`; a `handoff/` argument is refused, naming the `fix/` branch.
- **One merge-of-main helper (points 1 and 2).** Callers, every production site the §4 enumerator prints:
  open_pr.sh:149 (`merge -q --no-edit origin/main`), handoff_push.sh:176 (the update arm: `"$CODE"` then
  origin/main), handoff_push.sh:193 (the `$MM` arm), remerge_main.sh:52, and update_pr.sh:81 (`$C`) and :90
  (origin/main). Before merging, the helper runs the two installers, one source per driver command:
  `python3 tests/env_drift.py --install-merge-driver` (`install_merge_driver`, tests/env_drift.py:2173,
  the `claimnotes` command) and `python3 tools/merge/ledger_merge.py --install` (`install`,
  tools/merge/ledger_merge.py:505, the `ledgermerge` command, which merges tests/structure_budgets.json,
  tests/closures.json, tests/mutation_budgets.json, tests/case_closures.json, bugclasses.json and the D6
  register). Both write the worktree's common .git/config and read it back, idempotently; either failing
  refuses the merge with its message. `.gitattributes` names only the attributes (:13-14, :22-41); the
  helper copies no command string, so a new driver is one installer and one helper line.
- *One worktree predicate*: accept only a clean worktree whose HEAD is the tip of local branch $br.
  remerge_main.sh (detached allowed by its header, :12; reset at :52) checks out `-B $BR` before merging,
  so app_push.sh:587-592 never refuses a worktree remerge accepted.

## 3. Alternatives, and why each lost

- *Key by commit sha (today)*: lost on a clean merge, a second clone, a resolution; needed three readers.
- *Keep `reuse_verdict` and add arms*: one arm per caller in app_push.sh, a second reader in body_push.sh.
- *Fixed name `<tree>-<lanes>`, refspec skipped when listed (the verdict's first option)*: two pushers at
  one tree between one `ls-remote` and their push still collide, and `--atomic` then refuses the second
  branch; it needs the fallback anyway, and still fails it on every race. The unique name removes the race.
- *Fixed name, forced (`+`)*: overwrites the other run's receipt, losing its `Prepr-run`/`Prepr-wall-s`,
  which §5's wall-time measurement reads; and a forced ref update in a namespace the App writes widens what
  a seat push may rewrite.
- *Receipt pushed separately after the branch*: a second push per pusher, and a receipt can land for a
  branch push that failed; `--atomic` plus the bare re-push keeps one push in the normal case.
- *git notes on the tree*: one notes ref written by every concurrent pusher goes non-fast-forward.
- *Driver commands by `-c merge.<d>.driver=…` (revision 1)*: the strings would be a third copy beside the
  two installers; calling the installers keeps one source each.
- *Receipts deleted at each PR's merge by the merge train*: the train would need every receipt of a branch's
  ancestry; a key is shared by branches, so a per-PR delete removes a live sibling's. A set-difference over
  live trees in one owner does not.
- *A blanket `PREPR_SKIP_CODE` at the opener*: the refused shape (§2).
- *Per-step read sets*: unsound without measured reads (policy_lint reads `INERT` paths); a later group.

## 4. Sibling sites (enumerators)

- Coverage: `git grep -n -E 'app_push\.sh"? .*(--reuse|--row-only|--recarry)|PREPR_SKIP_CODE=|hpo-prepr-receipt|trailers:key=Prepr' -- tools .claude ':!*.md'`
  and `git grep -ln app_push.sh -- tools/audit/seat ':!*.md'`; all through app_push. merge_train.py through
  remerge_main.sh; body_patch.sh and handoff_push.sh add the refspec; dev/audit/rca/open_prepr_receipts.py
  is tracked at the base and reads only `refs/remotes/origin/handoff-body/` and
  `refs/tags/archive/handoff-body/` trailers (open_prepr_receipts.py:34); the fixer extends it to
  `refs/prepr-receipts/*`.
- Merges of main: `git grep -n -E 'merge( -q)? --no-edit( -q)? (origin/main|\$C|"\$CODE")' -- tools/audit/seat tools/pr ':!*.md'`.
  Production hits: the six in §2. Out of scope, each a self-test fixture: pr_args.sh:1587 (a grep of
  update_pr's message), app_push.sh:1115/1119/1401/1437 (fixtures building merges), and bus.sh:1814 (carried).
- Receipt namespace writers and deleters: `git grep -n 'prepr-receipts' -- tools ':!*.md'` (none at base).

## 5. Evidence plan

- **Failing tests first**, each instrument's own `--self-test`. prepr.sh `cover`: (a) H == T, (b) a clean
  merge of main past T from a second clone, (c) a conflict resolution, U the resolved paths, (d) row-only,
  (e) one byte of production code past T, (f) a receipt without the code lane, (g) no receipt, (h) a receipt
  ref under a two-part legacy name at T, skipped; each asserts the RECEIPT line and whether the code lane ran.
  app_push.sh, against a bare fixture remote: (p1) the push carries the refspec, atomically; **(p2) a second
  push at the same tree and lanes, a distinct receipt commit, succeeds and leaves at least one receipt `cover`
  reads as covering**; (p3) a third push at a tree already listed with those lanes adds no refspec; (p4) a
  pre-receive hook refusing `refs/prepr-receipts/*`: the branch lands, `RECEIPT: not published` printed, rc 0;
  (p5) a hook refusing the branch: rc non-zero, the :633 message.
  pr_args.sh, one row per merge site: open_pr, handoff_push update arm, handoff_push `$MM` arm, remerge_main,
  update_pr `$C`, update_pr main; each merges a claim-file and a ledger conflict through a clone **without**
  .git/config's merge section and asserts both resolved; open_pr.sh, update_pr.sh, remerge_main_selftest.py
  one row per other edge. prune_refs.py: a receipt on a live head's tree kept, one 25 h old on no live tree
  deleted untagged, one 1 h old kept.
- **Null controls.** Brief's: arm (e) runs the code lane with the fix and reverted; (a)-(d) skip only with
  it. Merge helper: each site's row with the installer call removed conflicts on the claim file.
  Publishing: (p2) fails with the receipt name built as `<tree>-<lanes>` (the revision-2 refspec, pushed
  unconditionally), as the spike above measured; (p4) fails with the bare re-push removed. Prune: the
  kept receipt deletes once its head is removed from the fixture's open set.
- **Finder harnesses (point 4).** None of the six round-11 overlays is in the tree at the base
  (`git ls-tree -r --name-only 5b5d86ff38 | grep -c <name>` prints 0 for prepr-receipt, opener-full-prepr,
  tick-loop-prepr-skip, prepr-ttl0-find, prepr-selftest-main-4rows, update-merge-no-driver). Per carry:
  Carry 0 (cost): no finder harness: owner report, the triage's 809 of 2096 ledger minutes. Carry 1
  (receipt lost): app_push.sh's real-git rows at :1409-1432 (`reuse_verdict` (a)/(b), the resolution row
  at :1120) are the harness, run at base and head; at the head they re-point at `cover`. Carry 2 (self-test):
  prepr.sh's ancestry-cache rows at :2268-2290 (`lreds`, TTL 0 and 3600) and `selftest_owed` rows at
  :3791-3794; the same-second and the alerts arms have none: no finder harness: owner report (P-R11-
  PREPR-SELFTEST-FLAKY, 194 min), and the fixer reproduces the four-row red on the reporting host class or
  dismisses it with the number. Carry 3 (edges): the remerge/update/open self-test rows at base (pr_args.sh
  :1587 for the update merge); the opener's close of a foreign PR and the merged-PR update: no finder
  harness: owner report (2026-11-16, 2026-12-02), synthetic fixtures named above.
- **Mutation targets:** U's H[p] ≠ M[p] term, the code-lane test of candidate selection, the row exclusion,
  the ownership test before `gh pr close`, the merged_at refusal, the helper's installer calls, the prune's
  live-tree test and its age test, the self-test's TTL-0 branch, the
  `-<receipt>` suffix of the ref name, the listed-already skip, and the bare re-push.
- **Measure before and after** at the fixer's base: prepr wall time per push (`open_prepr_receipts.py`
  extended to `Prepr-wall-s` by caller), share of first pushes with green CI, and the receipt namespace's
  size after one prune. Literals go only in `## Figures`. No goldens move; neither claim file is touched.

## 6. Hot files and serial position

After R11-CARRY-PREDICT (prepr.sh) and R11-RECUT-prepr-receipt (app_push.sh, body_push.sh): rebase onto both.
update_pr.sh and tick_loop.sh are R11-CARRY-RELAY-P12's, deferred: no edge, second to land rebases.
prune_refs.py and handoff_push.sh gain lines here. Open designs touching these files at this note's
time (verdict 41def683c8): design/R11-PRE-TOOLCHAIN-PIN a37706d599, design/R11-PRE-PARALLEL-PIPELINE
a21ad55901, design/R11-PRE-SHARED-FILES 20cafac7df, design/R11-INSTR-head-readiness 63adc2d194; none
claims receipt coverage, the merge-of-main installers or the receipt-ref lifecycle, so this is serial order,
not a seam conflict. Carry: R11-INSTR-prepr-once (decision: orchestrator, serial position) The removed
`reuse_verdict` pays the structure metrics first; any raise is asked of the owner before the push.

## Notes for the fixer

- The legacy `Prepr:` trailer source in `cover`: name the enumerator that proves no open PR's handoff-body carries one at your head and drop the arm, or keep it with that enumerator in a comment. Carry: R11-INSTR-prepr-once
- bus.sh:1814 merges main into a carry fixture with no driver; confirm the fixture holds no claim or ledger file. Carry: dismissed: self-test fixture only
- On GNU find a same-second file matches `-mmin -1` and not `-mmin -0`, so TTL 0 already misses on Linux; reproduce the four-row red where reported or dismiss it with the number. Carry: dismissed: re-measure at fixer base
- `selftest_owed` already gates 3h; measure the carried "runs on a push that moved no tools/pr file" and dismiss with the count if built. Carry: dismissed: built at main, re-measure
- The dead-holder branch-lock wait (2026-11-16) was not re-measured; tests/gate_lock.py frees an expired lease by pid. Carry: dismissed: not re-measured here
- The raise body's architecture score at two heads: no score call in body_push.sh or open_pr.sh at base; find where `budget_raise_gate.py` reads it and score once at the head `cover` judged, or dismiss. Carry: dismissed: locate before building
- A handoff body whose `## Head` names the previous tip: re-measure against `head_note.py` under `--recarry`. Carry: dismissed: re-measure at fixer base
