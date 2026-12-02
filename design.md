# Design: R11-INSTR-prepr-once (size L)

Base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main). Neither predecessor has a handoff head:
R11-RECUT-prepr-receipt has only handoff-wip ac3a73de63 (its C1/C2 arms in body_push.sh, read as
the shape it will merge), and R11-CARRY-PREDICT has none. Re-read both merged diffs before dispatch (designer.md step 9).

## 1. Owning seam

**Owner: tools/pr/prepr.sh**, with the receipt logic in one new receipt module beside it under
tools/pr/ (Python, with its own self-test; the fixer names it and classifies it in a measured closure
or `INERT`, per CLAUDE.md). It writes the receipt, and it alone answers "what does a receipt cover at this
head". Callers only: tools/pr/app_push.sh (publishes the receipt and stops judging coverage);
tools/audit/seat/body_push.sh (its `Prepr:` trailer becomes one input of the same reader); and
open_pr.sh, update_pr.sh, remerge_main.sh, body_patch.sh, handoff_push.sh, and tick_loop.sh through
cloud_relay.sh → update_pr.sh, all of which reach prepr only through app_push.sh. tests/seam_map.json
maps coordinator methods only (0 entries under tools/), so ownership follows fixer.md step 17: one
owner per concern. Today three readers judge coverage: `reuse_verdict` (app_push.sh:270), the code
half of `row_only_verdict` and `recarry_verdict` (app_push.sh), and `prepr_trailer` (body_push.sh:108).
This group leaves one reader.

## 2. Shape

**Receipt (written by prepr.sh on every passing run, including a scoped one):** the key is the
tree prepr measured, HEAD^{tree} at run start, over a clean tree. That key is content-addressed, so
a second clone, a rebase that reproduces the tree, and a cherry-pick all find it. The receipt also
records the lanes the run executed: the code-step names, closures ran or skipped, and the self-test
ran or skipped. It records the base and main tip it ran against, wall seconds, the caller
(`fixer`, `open`, `update`, `recarry`, `relay`), and the start time. It is stored as an unreferenced
commit with an empty tree, trailers `Prepr-key`/`Prepr-lanes`/`Prepr-run`/`Prepr-wall-s` (the
prototype's format on origin's 497 `refs/prepr-receipts/*` refs, measured by `git ls-remote origin
'refs/prepr-receipts/*' | wc -l`). The git-dir file `hpo-prepr-receipt` stays as the local copy.
**prepr.sh never pushes.** Every pusher adds one refspec, `<receipt>:refs/prepr-receipts/<tree>-<lanes>`,
to the push it already makes, as the App, so nothing outside the existing push is published.

**Reader (the only one):** `cover(H)` runs at prepr's start, before step 1b0.
1. Candidates are, in this order: the local file; origin `refs/prepr-receipts/<T>-*` for T in the trees
   of commits in `BASE..H` (all parents, nearest first, at most 64, one `ls-remote` with patterns);
   and the legacy `Prepr: <sha> <tree>` trailer on handoff-body/<topic>, including RECUT's parent-tip arm,
   until no open PR carries one. The trailer is a source, not a second judge.
2. For the nearest candidate T whose lanes include the code lane, compute the uncovered set
   U = { p : H[p] ≠ T[p] and H[p] ≠ M[p] }. M is `merge-base(H, origin/main)`, required on origin/main's
   first-parent chain; that is today's arm, kept and not widened. Remove the PR's own delivery row from U
   (`ROW_DIR/<n>.md`, as `reuse_verdict` does now).
3. The verdict: U empty means the code lane is covered and no slot is taken. Otherwise the code lane
   runs, and step 3h runs only when `selftest_owed` matches U (not `BASE...HEAD`). Closures are unchanged:
   callers keep `PREPR_SKIP_CLOSURES=1` and closures-autofix repairs them. The merged-tree steps
   (`merged_steps`: structure on the merge, ci predict) and the body, contract and carry checks run on every push.
4. One line: `RECEIPT: covered by <T12> (<caller>, <lanes>) | uncovered <n> path(s): <first 3> | none: <why>`,
   where `<why>` is one of no-receipt, not-ancestor, main-off-chain or code-lane-absent, as RECUT's C2 names them.

This is the owner's ruling (RULINGS.md, 2026-11-04: "a heavy pre-PR script runs once per code; a fixer's
run is not repeated at the opening") carried by the receipt. A pusher runs only code no receipt
measured. With no receipt, U is the PR's own diff, which is fixer.md step 5's scoped prepr: closures
skipped, code run for the delta since the last clean run. **The refused R11-OPENER-SCOPED-PREPR
shape**, an opener with a blanket `PREPR_SKIP_CODE`, is not reintroduced: no caller sets
`PREPR_SKIP_CODE` any more. It stays an explicit override for the fixer and the roster's hotfix
default (`hotfix_scope`). App_push's `--reuse` keeps its flag and prints `cover`'s line. `--row-only`
keeps its body test (the body is the live one plus one `## Head` note), and `--recarry` keeps its head
note, but none of them reads `Prepr:` or computes merges for coverage.

```
fixer: prepr.sh ─ pass ─► receipt commit (local) ─► body_push/handoff_push push +refspec ─► origin refs/prepr-receipts/<T>-<lanes>
opener/update/relay/remerge ─► app_push ─► prepr.sh: cover(H) ─ ls-remote/fetch receipts ─► U ─► code lane iff U≠∅
                                         └─ push branch + refspec of this run's receipt (caller=open|update|…)
```

**Invariants.** (i) A receipt never covers a path it did not measure: the only coverage outside T
is main's own first-parent content, which is today's trust. (ii) A scoped receipt (no code lane)
covers no code. (iii) The receipt is written only on rc=0, a clean tree and an unmoved HEAD
(`receipt_write`, prepr.sh:1750, unchanged). (iv) A pusher never takes the closures lane.

**Self-test, hermetic.** All of the following are set once at `--self-test` entry: `HPO_STATE_DIR`,
`PREPR_GH`, the alerts read, the git-dir receipt and the origin receipt refs, each pointed inside the
self-test's tmp root, with every row that wants live behaviour opting in. Today `PREPR_NO_ALERTS=1`
and `PREPR_ANCESTRY_TTL_S=0` are exported only at prepr.sh:2164-2165, partway through. The ancestry
cache age moves from `find -mmin "-$((ttl / 60))"` (prepr.sh:1463, minute-granular, and BSD/GNU
rounding differ) to whole seconds read through `python3 -I` `os.stat`. TTL 0 becomes an explicit "no
cache" branch. Re-measured here on GNU find: a file written this second matches `-mmin -1` and not
`-mmin -0`, so on this host TTL 0 already misses. The four-row red must be reproduced with the finder's
overlay (prepr-ttl0-find) before it is built; on a Darwin host the rounding is the suspect.
`selftest_owed` already gates step 3h at prepr.sh:4746. What is new is that it reads U.

**Pusher edges, each a shared predicate in tools/audit/seat/pr_args.sh, which every pusher already sources:**
- *Close only what this run opened.* `op_close_unrowed` (open_pr.sh:70-97) closes the #N grepped from
  p1.log with no ownership test (open_pr.sh:86). It may close only when the API shows head.ref == $BR,
  head.repo == origin, the author is the App, and creation is after this run's start. Otherwise it leaves
  the PR open and prints why.
- *A diverged re-open is refused before minting.* If origin/$BR exists and is not an ancestor of the
  new head, the refusal names the fix: update_pr.sh for an open PR; for a closed or merged one, delete
  the stale branch or use a new topic. Today the plain push dies after minting (app_push.sh:633).
- *update_pr.sh refuses a merged PR.* It reads `pulls?state=all&head=` before the worktree is set up.
  If merged_at is set it refuses with the number and the merge commit. Today it only finds no *open* PR
  and exits 1 after locking (update_pr.sh:78-79). The usage line says the branch is `fix/<topic>` with
  `fix/` dropped for the topic; a `handoff/` argument is refused, naming the `fix/` branch.
- *One merge-of-main helper.* It runs `git merge` with every driver `.gitattributes` names
  (`merge=claimnotes`) passed by `-c merge.<d>.driver=…` from the tree's own declaration, so a
  `relay-tools` worktree or a fresh clone without .git/config's section still merges claim files.
  update_pr.sh:90 and remerge_main.sh both use it.
- *One worktree predicate.* Accept a worktree only when HEAD is the tip of a local branch $br and it is
  clean. remerge_main.sh (reset at :52, detached allowed by its header at :12) checks out `-B $BR` before
  merging, so app_push.sh:587-592 never sees a worktree that remerge accepted.

## 3. Alternatives, and why each lost

- *Key by commit sha (today).* It is lost on a clean merge, a second clone or a conflict resolution, and
  it needed three readers to rebuild coverage from merges.
- *Keep `reuse_verdict` and add arms (the RECUT direction, extended).* Each new case (resolution,
  relay, remerge) adds an arm to a reader in app_push.sh, while body_push.sh holds a second one. Coverage
  then lives in two files and the arms grow per caller.
- *git notes on the tree object.* One notes ref is written by every concurrent pusher, so pushes become
  non-fast-forward. Per-key refs never contend.
- *A blanket `PREPR_SKIP_CODE` at the opener* is the refused shape (see §2).
- *Per-step read sets for prepr's code steps* (run policy_lint only when U reaches its inputs). Unsound
  without a measured read set, because policy_lint reads paths that are `INERT` to tests/closure.py. Left
  out of this group: U already removes the measured repeats, and a later group can add measured step reads.

## 4. Sibling sites (enumerator)

`git grep -n -E 'app_push\.sh"? .*(--reuse|--row-only|--recarry)|PREPR_SKIP_CODE=|hpo-prepr-receipt|trailers:key=Prepr' -- tools .claude ':!*.md'`
and `git grep -ln app_push.sh -- tools/audit/seat ':!*.md'`. Every caller is covered through app_push.
merge_train.py is covered through remerge_main.sh. body_patch.sh and handoff_push.sh are in scope: both
push and must add the refspec. dev/audit/rca/open_prepr_receipts.py moves from parsing trailers to
reading receipt refs.

## 5. Evidence plan

- **Failing tests first** (each instrument's own `--self-test`). In prepr.sh: `cover` on (a) H == T,
  (b) a clean merge of main past T from a second clone, (c) a conflict resolution, where U is the
  resolved paths only, (d) the delivery-row-only commit, (e) one byte of production code past T,
  (f) a scoped receipt with no code lane, (g) no receipt. Each asserts the RECEIPT line and whether
  the code lane ran. In app_push.sh: the push carries the receipt refspec. In open_pr.sh, update_pr.sh,
  remerge_main_selftest.py and pr_args.sh: one row per pusher edge in §2.
- **Null control (the brief's).** Arm (e) runs the code lane both with the fix and with it reverted.
  Arms (a) to (d) skip it only with the fix. The arm under test moves only the covered case.
- **Finder harnesses:** the round-11 overlays named in the brief's carries, mostly local, so each is
  re-run at the fix's base and at its head. One that is not in the tree is recorded as "no finder harness:
  owner report" with the triage's figure (Carry 0).
- **Mutation targets:** the H[p] ≠ M[p] term of U (dropping it re-runs on every main merge), the
  code-lane test of candidate selection, the row exclusion, the ownership test before `gh pr close`,
  the merged_at refusal, the driver `-c` in the merge helper, and the self-test's TTL-0 branch.
- **Measure before and after** at the fixer's base. The before figures are prepr wall time per push
  (`open_prepr_receipts.py` over the window, extended to read `Prepr-wall-s` by caller) and the share of
  first pushes whose CI is green (first head of each PR in the window, its check-runs). The after figures
  are the same two over the first merged window. Literals go only in `## Figures`. No goldens move, and
  neither claim file is touched.

## 6. Hot files and serial position

After R11-CARRY-PREDICT (prepr.sh) and R11-RECUT-prepr-receipt (app_push.sh, body_push.sh): rebase
onto both. update_pr.sh and tick_loop.sh are R11-CARRY-RELAY-P12's, which is deferred, so there is no
edge, and whichever lands second rebases. tick_loop.sh needs no edit here, because the relay reaches
prepr through update_pr.sh. A new tracked file and the removed `reuse_verdict` move the structure metrics.
Pay by the removal first. Any raise is asked of the owner before the push (CLAUDE.md rule 2).

## Notes for the fixer

- At 95e30c6d40, GNU find gives `-mmin -0` no match on a same-second file, so TTL 0 already disables the cache on Linux. Reproduce the four-row red on the overlay's host before building, or dismiss that row with the number. Carry: dismissed: re-measure at fixer base (item 5e1a0c01)
- `selftest_owed` (prepr.sh:1838) already decides step 3h at 4746. The carried "runs on a push that moved no tools/pr file" may be built already, so measure it and dismiss it with the count of 3h runs whose diff held no input. Carry: dismissed: built at main, re-measure (item 6b2d9e14)
- The dead-holder branch-lock wait (2026-11-16) was not re-measured. tests/gate_lock.py frees an expired lease by pid. Reproduce it or dismiss it. Carry: dismissed: not re-measured here (item 7c3f1a25)
- The raise body's architecture score (body_push.sh versus open_pr.sh at different heads) has no score invocation in either script at this base. Find where `budget_raise_gate.py` reads it. If the two heads differ, score once at the head `cover` judged; otherwise dismiss with the reading. Carry: dismissed: locate before building (item 8d4e2b36)
- A handoff body whose `## Head` names the previous tip (P-R11-28): re-measure against `head_note.py`, which already names the new head under `--recarry`. Carry: dismissed: re-measure at fixer base (item 9e5f3c47)
