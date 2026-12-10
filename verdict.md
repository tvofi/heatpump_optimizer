Fix review: merge 4d39fb6ac3dbb35bae2e871791f584873a3a5616

bus-nonce: babb9a03e9afdcdeacad4c4ffefda7ed
pending-ci: gate

## Findings

- Residual: `tests/entities.py`'s `_PYC_SEAT` wiring check passes for a `verify_eight.py` worker that opens `mt.source_swapped(...)` with `pass` as its body and runs `tests/features.py` after the `with` exits (mutant V5b of round 2, carried unchanged: this round's delta does not touch the PR's own diff). Carry: dismissed: a hand-built shape no edit of this code plausibly produces; the mechanism's own mutants V1 to V4 are killed
- Out of scope: `verify_eight.py`'s `DEFAULT_TARGETS` predate this PR and no longer match `early_cutoff.py`'s inventory (round 2, unchanged). Carry: dismissed: pre-existing, and the tool refuses by name and drives any explicit 'LINE KIND' site

## Evidence

- Round 3: a delta review over the reviewed head a7cb46718445811653e2df7201429b69b8e66339 (fix-review.md step 12). The live PR head (REST `pulls/4218`) is 4d39fb6ac3dbb35bae2e871791f584873a3a5616 (`ev/HEAD.txt`).
- The delta is one commit: 4d39fb6ac3, which merges origin/main 12c3eaaad8 into the branch. `review_carry.py a7cb467184 4d39fb6ac3` prints `CARRY`: 0 of 1 branch-only commits are non-merge (`ev/carry.txt`).
- The merge resolution is git's own. `git merge-tree --write-tree a7cb467184 12c3eaaad8` writes tree 39c27945ed. That equals the head's tree byte for byte (`LEDGER-MERGE: resolved tests/closures.json`). The PR's three-dot diff against main is unchanged from round 2, excluding the ledger-merged `tests/closures.json`: its +/- lines are identical, and its 5 paths are the same.
- `git merge-tree --write-tree origin/main 4d39fb6ac3` exits 0 with no conflict. origin/main is 12c3eaaad8, so the head is current.
- The previous block (`ci-red-inherited`: instrument-self-tests steps 25 and 57) is resolved at this head when run locally (`ev/ist_local.txt`):
  - `dev/audit/harnesses/owner_only_channel.py` gives `RESULT arms=48 failed=0`, `OWNER-ONLY CHANNEL HELD`.
  - `tools/audit/check_scopes.py --repo . --self-test` gives `SELF-TEST passed (every perturbed scope refused)`.
- Vacuous probe at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- No `custom_components/**` or `www/**` path is in the PR's diff, so no D12 axis is reached and the review does not widen. `VERSION`, the manifest and the notes heading move only through main's v10.2.6 stamp, which arrived by the merge. None of them is in the PR's three-dot diff, and neither are the claim files.
- CI at the head: `merge_train.py classify 4d39fb6ac3 --pr 4218` printed `WAIT 4d39fb6ac3dbb35bae2e871791f584873a3a5616 pending: gate red: none` (rc 3) on every poll from about 07:50 to 08:20 UTC; the REST check-runs listing shows the head's runs queued, `prelude` included, with none red. Per the brief this verdict carries `pending-ci: gate`: the relay posts it once CI is green at this head and refuses it over a red (`ev/classify.log`). The round-2 code review and its mutation proof (V1 to V4 killed; entities `ALL 2934 ENTITY CHECKS PASSED`) carry, because the PR's own diff is unchanged.
