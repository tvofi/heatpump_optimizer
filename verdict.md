Fix review: blocked c61608198765ebd96a7cc877d91595376959d3d8 mutation-vacuous: M4 walls.tsv writer deleted, M5 reused-walls carry dropped, M9 lane measure failure ignored, M10 lanes' wait rc ignored

bus-nonce: 385bb76523cefff033f553234af89668

Round: first (full review, no earlier verdict).

## Block

The PR's own mutants hold: M1 (plain `nproc`) and M2 (sort by plan position only) are killed by "the coverage lanes' queue runs each script once, longest-timed unit first". Four other mutants of lines this PR adds to `tools/coverage/coverage_tree.sh` survive every check of `tests/entities.py`'s coverage block (ev/mutants.txt):

- M4: the new last `awk` writes to /dev/null instead of `$OUT/per/walls.tsv`. SURVIVED. No check reads the walls.tsv the stage writes; the test only plants one in the reuse dir. The body's "the stage now writes that file beside provenance.tsv" and "later pushes order by walls.tsv" are therefore unpinned.
- M5: the `$2 == "reused"` branch drops the reused script instead of carrying the base's wall. SURVIVED.
- M9: in `lane()`, `measure ... || return 1` becomes `|| true`. SURVIVED.
- M10: `run_plan`'s `[ "$rc" -eq 0 ] || exit 1` after the lanes' wait becomes `true`. SURVIVED. Since this PR the multi-lane queue is the default on every CI runner (nproc 4). In that path, a descendant timeout or combine failure in a lane gets the "left descendants still running" line but no refusing exit. CI runs `coverage_tree.sh fast || true` and grades whatever coverage.json was written, so it grades a union with that script missing: the #2632 silent mode. The existing late-descendant check drives only `lanes="1"` and reads only the message, not the exit.

The repair is to pin each of these, or delete what cannot be pinned. Pins that would kill them: assert out/per/walls.tsv holds each measured script's wall and each reused script's base wall; and drive the late-refused case with `lanes="4"`, asserting that the stage exits non-zero and writes no coverage.json.

## Findings

- Note: stale-body: the body's figures (old 3331 s / new 1522 s at 97ee8f2, sha1 3d40a3d8...) are not the ones the exemption entry and evidence file carry (2351 s / 1065 s at 46536c96, sha1 58b74c46...). Its Friction line says the `machinery_budgets.json` exemption is "pending owner confirmation", but the entry is already in the diff, and no owner review is on the PR. `budget-raise-gate` is green at the head. Carry: dismissed: paperwork the re-cut's body update settles; the owner's confirmation of the exemption stays the fixer's open question
- Note: ciproxy-mismatch: the dispatch says ciproxy/4332-c6160819 is VERDICT: PASS at this head. Its RESULT.md (commit d4e01105) reads `VERDICT: FAIL`, and its only failure is tests/stress.py's host-relative CPU budget (70.28x against 68.54x). Nothing this diff touches is in stress.py's path. Carry: dismissed: host-relative budget outside this diff; the GitHub gate decides

## Evidence

- RESULT: the reviewed head is c61608198765ebd96a7cc877d91595376959d3d8, the same as the PR's live head (REST pulls/4332).
- RESULT: `git merge-tree --write-tree origin/main` exits 0, so the head merges cleanly (ev/merge-tree.txt).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched by the three-dot diff. dev/governance/roles/ is unchanged between the merge base and main.
- RESULT: the vacuous probe prints PASS with 0 changed production files. That covers no line of this diff, because tools/ and .github/ are outside its production set (ev/vacuous_probe.txt).
- RESULT: mutants run with the reviewer-built harness ev/crv_harness.py, not the finder's. It execs tests/entities.py's block from `def _coverage_revalidation` up to the late-descendant comment under a minimal R shim; the unmutated head passes all 3 checks. Killed: M1, M2, M3 (no plan_view+doc_claims unit), M7 (untimed units first), M8 (queue bypassed). M6 (cp in place of mv) never drains the queue, so it hangs, which reads as killed. Survived: M4, M5, M9, M10. M9 and M10 touch only the multi-lane path. No check outside this block drives more than one lane: its late-descendant checks use lanes="1".
- RESULT: D12 matrix: no path under custom_components/ or www/ is touched, so no axis is reached.
- RESULT: CI: classify printed `WAIT ... pending: gate red: none` (rc 3, ev/classify.txt), with `gate` in progress. `tests / nightly-status` is red but is not in the owed-reds set. The block does not turn on CI.
- RESULT: not re-derived: the ci_time figures (2351/1065 s and 3331/1522 s) and the coverage.json identity sha1s. Re-deriving them takes about an hour of two-instrument coverage runs, and the block stands regardless.
