Fix review: merge 99194347cb3d17c3deecefdad7da9abc93cc7f72

bus-nonce: 310a2fdadc70abdcce0999a2042579b9

Round 1 (first review, full scope).

## Evidence
- Scope: dependabot pip-group bump at head 99194347cb3d17c3deecefdad7da9abc93cc7f72, merge base 31acef601d0d1d85bf4bc2029f5662188e1f28b1; three-dot diff touches only tests/requirements-ci.txt (idna) and tests/requirements-typing.txt (14 packages), ev/diffstat.txt. No production, golden, claim, budget, closure or policy file is touched.
- Diff shape: every changed line is either a NAME==VERSION pin or a sha256 --hash line (grep of non-hash changed lines: empty); the 14 package/version moves match the body's table exactly, ev/version-lines.txt.
- Hash provenance: every pinned sha256 of the 15 changed pins is a digest PyPI publishes for that exact release, none unpublished (pinned count equals PyPI file count for each), ev/hash-check.txt; checker built by this reviewer ($HOME/hashchk.py, out of tree), not a finder's instrument.
- Step 1 mutation proof: no production line exists to delete; vacuous_probe.py (round note) prints VACUOUS-PROBE: PASS, 0 changed production files, rules A/B/C 0, ev/vacuous-probe.txt. tests / mutation green at the head.
- Steps 2, 3, 9: the body names no finder's harness, null control or both-ends claim; a dependency bump carries none, and the review packet records none.
- Step 4: both claim files byte-identical to the merge base (ev/claims.txt); env_drift --all not re-run locally because no solver or runtime dependency moved (numpy, scipy, highspy pins untouched) and CI's tests / fast 1-4 and tests / replay lanes are cited instead.
- Step 5: VERSION, manifest version and RELEASE_NOTES.md untouched.
- Step 6 / D12: nothing under custom_components/ or www/, so no D12 axis is reached; the change is one seam (the pinned test environment), no enumeration rule owed.
- Step 13: git merge-tree --write-tree origin/main 99194347cb3d17c3deecefdad7da9abc93cc7f72 exits 0, no conflict.
- Steps 11, 12: merge_train.py classify at the head prints GREEN 99194347cb3d17c3deecefdad7da9abc93cc7f72 pending: none red: none (ev/classify.txt); owed-reds set is tests / mutation, tests / typing, validate / validate-hacs, all green, so no red is owed an answer. PR head re-read via REST equals 99194347cb3d17c3deecefdad7da9abc93cc7f72.
- Review packet refusal head-ready was a GraphQL 403 inside classify's live-head read from this cloud seat; classify was re-run directly and read GREEN.
