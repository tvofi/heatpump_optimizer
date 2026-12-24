Fix review: merge 41b7402ce68999070b5f4083db55e62280c4e9c6

Group R12-SEAM-test-gates-F, first review round. Base (merge base) 7e94959af0; main read at 29be5a7849.

RESULT merge with main: clean. `git merge-tree --write-tree origin/main <head>` exits 0 (tree b5a794680d), and no claim file is in the diff.
RESULT scope: 10 files, none under `custom_components/`; `VERSION`, the manifest, the notes, the goldens, the claim files and every `*_budgets.json` are untouched, so there is no drift to claim.

## Harnesses

The finders' harnesses for these nine ids are on no ref I could fetch (the round's plan says the harnesses of 173 routed findings are not on origin). Each reading below is from my own rebuild, made from the finding's published metric and perturbation, not the finder's file and not the fixer's. The leads were read with the verifier's `harnesses/s9` h_b, h_d and h_c61 from `handoff/audit-r12-verify-d5-late`.

| finding | base | head |
|---|---|---|
| D3-s3-01 | 3 of 11114 generated mutants do not parse (all `CONST`); a planted `°C` guard gives `if False` with no colon | 0 of 11114; `if False:`. The site list differs in those three mutants only |
| D3-s2-01 | the typing ruler drives with no interpreter set | skipped with a printed reason; no workflow sets `HPO_TYPING_PYTHON` |
| D3-s1-04 | `features_cycle.py` ends with 105 package modules loaded, the coordinator among them | 6, coordinator not loaded; 3 checks pass |
| D9-s3-04, held memory | a history of twice the rows holds 3.63 MB, under the 8 MiB limit. Its stored size, 645 KiB, was already over the 512 KiB limit, so this plant went red at base through that half | over both limits (2.6 MiB and 485 KiB) |
| D9-s3-04, import peak | no limit | clean 108.8 against 119.4 MiB passes; a planted 122 MiB import reads 231.0 and fails; an unresolvable base ref gives no reading, which fails the check |
| D9-s3-08 | every real pause in `optimizer.py` zeroed: lane green | `real_yields` red on both scenarios tried |
| D9-s3-06 | 5300 calls planted in another module: 10808 to 16108, red | the same: fixed before this group, as the body says |
| D9-s3-05 | not run at base | open: a planted leak of about 90 B per cycle reads 137 and 149 and passes the 512 B floor. Clean readings were 24, 26, 42 and 53 against floorless limits of 48 and 57, so removing the floor leaves as little as 4 B of room |
| D9-s3-07 | not run | open: `_measure` still drops the building type and the cycling cost, read in the code. The held commit was read in part and not run |
| D9-s3-02 | not run | open; the 20 of 54 count and the 4 minute cost are the body's, not re-derived |

## Mutation proof

Perturbations planted by hand, `tests/entities.py` run whole.

- Unmodified head: 3326 of 3326 pass.
- Leads 19, 20, 21, 23, 27, 28, 29, 30 and 31 planted together: the head fails 16 checks, among them the check the body names for each lead. The same plants at base fail 5 of 3293, none of them the check the body names.
- D3-s3-01, D3-s2-01 and leads 24, 25 and 33 planted together at the head: each named check red.
- Leads 17 and 18 planted together at the head, `tests/features.py` run whole: 2 of 6488 fail, exactly the two named checks (the small tank reaches 60.0 °C against 55.0; the unnamed key is printed).
- Verifier's harness: lead 20 `requires()` goes from `[]` to the bare call; lead 22 from `[]` to the planted field; lead 24 from 16 facts without a plant to 0; lead 27 from no reader to one. Leads 19, 21 and 23 raise an error there at the head, as the body says.
- Lead 32's perturbation was not re-run. Lead 26 is a comment.

## Merged tree

Head merged with main 29be5a7849 in a scratch worktree, tree b5a794680d: `tests/entities.py` 3328 of 3328, `tests/features.py` 6488 of 6488, `tests/cycle_lane.py` 30 of 30, `tests/features_cycle.py` 3 of 3, `tests/structure.py`, `tests/comment_ratchet.py` and `tests/class_ratchet.py` pass. The new exact-set checks therefore hold on main's newer code as well.

## Not run

`tests/stress.py` whole and the mutation table (heavy runs are CI's), and `cycle_lane.py --self-check`. The fixer's scoped prepr result had not reached my inbox.

## Notes

Note: harness: the finders' harnesses for the nine ids are not on origin, so these readings rest on rebuilds.
Carry: dismissed: known round-wide gap, recorded in the round's plan

Note: residual: `real_yields` has a slack of one. Zeroing only the third pause (`optimizer.py:6061`) reads 14 of floor 14 and 11 of floor 11, green. Zeroing either of the other two sites is red. The docstring states the floor as restarts plus later starts, so this is inside what the check claims.
Carry: R12-SEAM-test-gates-F

Note: open-findings: D9-s3-02 and D9-s3-07 wait for an owner ruling, which `fixer.md` allows an own-group carry for. D9-s3-05 names no pending ruling and no planned split, so its carry fits neither exception; the measurement above supports the reason given for leaving it open. The orchestrator should rule on it with the other two.
Carry: R12-SEAM-test-gates-F

Note: stale-body: `## Null control` says the diff holds two files, both under `tests/`; it holds ten, one of them `dev/audit/config/scopes.json`.
Carry: dismissed: body text only, correct it when the pull request opens

Note: body-claim: for leads 19, 21, 28 and 30 another check already went red at base under my plant ("heavy-slot hold: a legacy slot with no pid is freed on expiry", "each of the 10 published roles is drawn exactly when assigned", "pages.yml is not a gate file, and is classified", "and the arm fires on exactly the pathspec policy-docs restores from the base"). So "no check covered it before" for lead 21 does not hold, and the new checks there add precision, not first coverage.
Carry: dismissed: body text only, the checks are sound
