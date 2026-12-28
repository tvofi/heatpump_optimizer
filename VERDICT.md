Fix review: merge d29f5d5e5dc4983a8c0106814909118f8bf970bf

bus-nonce: a59ed2134e9b536312a0733c5ac44d0a

Round: 6 (delta merge-resolution fix-review after r5 approval in probe/rev-4961-cb42d945 at 483b4932dacebc0409d24063dca70b67be042990)
Head: d29f5d5e5dc4983a8c0106814909118f8bf970bf (refs/heads/fix/r12-batch-tools-7)
Prior approved head: 483b4932dacebc0409d24063dca70b67be042990 (base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af)
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a

## Delta Findings

1. Merge ancestry and tree parity: `483b4932dace` and `5316ce35843d` are both ancestors of `d29f5d5e5dc4`. `d29f5d5e5dc4` has the identical tree to merge commit `1ff327eb162e`, and parent `32c488f37876` has the identical tree to `483b4932dace`.
2. Three-dot patch identity: `git diff -U0 0a62438dcd9d 483b4932dace` and `git diff -U0 5316ce35843d d29f5d5e5dc4` (ignoring `index`/`@@` headers) are identical (`PATCHES_IDENTICAL`) across all 20 files. No `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or claim files are touched.
3. Conflict resolution (`dev/audit/README.md`): `git merge-tree --write-tree 5316ce35843d 483b4932dace` conflicted only on `dev/audit/README.md` (tree `6648ea7a3f50`). Diffing `6648ea7a3f50` against `d29f5d5e5dc4` touches only `dev/audit/README.md`, retaining `#3394` (line 29) and `standing-roster.md` removal (line 33) from `origin/main` (#4963) while keeping `tools/audit/seat/finder_overlap.py` (lines 30-31) from `#4961`. No conflict markers remain; issue references `#201`/`#3394` match `origin/main`.
4. Other auto-merged paths (`dev/audit/config/scopes.json`, `dev/governance/roles/fix-review.md`, `tools/pr/prepr.sh`): non-overlapping hunks merged cleanly; `scopes.json` and `bugclasses.json` parse as valid JSON; `bash -n tools/pr/prepr.sh` exits 0.
5. `dev/programme/delivery/4961.md`: already added in `ebb706d1c7` (ancestor of `483b4932dace`), intact as a single line matching `4963.md` / `4982.md` format.
6. Live mergeability and checks:
   - `git merge-tree --write-tree origin/main d29f5d5e5dc4`: rc=0 (tree `846f6aab23cb`).
   - `git diff --check 5316ce35843d d29f5d5e5dc4`: rc=0.
   - `git diff 5316ce35843d...origin/main -- dev/governance/roles/`: empty.
   - `review_carry.py 483b4932dace d29f5d5e5dc4`: `FRESH-REVIEW` (rc=1, expected due to manual conflict resolution in `1ff327eb162e`).
   - `ref_privacy.py --check`: rc=0 (38 file(s) with push site, 14 guarded, 2172 line(s) added since `5316ce35843d`, 0 refused).
   - `ref_privacy.py guard --ref refs/heads/fix/r12-batch-tools-7 --commits d29f5d5e5dc4 --over 5316ce35843d`: rc=0.
   - `tmp_paths.py --check`: rc=0 (0 refused, 0 stale allow entries).
   - `node tools/policy/policy_lint.mjs --budgets`: rc=0 (`dev/audit/README.md` 276/321 lines, ~5981/6059 tokens; `dev/governance/roles/fix-review.md` 139/140 lines, ~2635/2775 tokens; corpus ~71100, cap 71488 +band 500).
   - Full `node tools/policy/policy_lint.mjs` was not run to completion here (exceeded quick delta window; printed `fatal: Not a valid object name audit-round2-evidence` on `--no-tags` checkout).

RESULT verdict=merge
RESULT primary_class=none
RESULT blocking_findings=0
RESULT notes=0
RESULT head=d29f5d5e5dc4983a8c0106814909118f8bf970bf
RESULT prior_approved_head=483b4932dacebc0409d24063dca70b67be042990
RESULT origin_main=5316ce35843dce194572cc44c6ccf5796ab4b40a
RESULT merge_tree_rc=0
