Fix review: blocked efbbad0e09f5efc9de6729406cc9a43186d079c2 ci-red: tests / fast (3.14, 4/4) and governance / instrument-self-tests are red at the head, and both reproduce identically at origin/main 44bcd60824; the PR's own delta is clean

bus-nonce: b156732e1645fa064295f9dd3ed0b3ef

## Block

`merge_train.py classify efbbad0e0 --pr 4067` exited 1 and printed `RED efbbad0e09f5efc9de6729406cc9a43186d079c2 pending: gate red: none introduced: 2`, with `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline` and `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (`ev/classify.txt`). The live check runs (`ev/check_runs.txt`) also have `tests / fast (3.14, 4/4)` failing. The relay refuses a `merge` over a red (C8), so this head cannot take one. The three reds:

- `tests / fast (3.14, 4/4)`: `tests/guard_pins.py` raised `KeyError: 'Buffer tank: 35 L'` in `_topology_pins` (guard_pins.py:6458). This is main's #4146 topology pin reading the slot label that main's #4196 renamed.
- `governance / instrument-self-tests`: `python3 -I dev/audit/harnesses/owner_only_channel.py` printed `OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape (...) passes check_scopes`, `RESULT arms=48 failed=1`.
- `governance / instrument-self-tests`: `tools/audit/check_scopes.py --self-test --repo .` printed `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...)`.

None of the three is this PR's. Each reproduces byte-identically at origin/main 44bcd60824, the merge base, in a separate worktree (`ev/red_repro.txt`). Main's own push run at 44bcd60824 has `gate` `failure` (`ev/main_checks.txt`). This PR's diff touches neither `tests/guard_pins.py`, `topology.py`, `owner_only_channel.py` nor `check_scopes.py`, and its delta is main-merge only. The head needs main repaired and merged in. The review below is otherwise complete: once main is green, a re-review of the new head is its delta only, and this verdict's evidence carries.

This is the ninth fix-review verdict on #4067. It is a later round over the reviewed head da591ca2f02f9cb542bafc4e0ecd398703327813 (packet `## Review scope: delta`). Head measured: efbbad0e09f5efc9de6729406cc9a43186d079c2, the live head per the REST pulls API (`ev/HEAD.txt`).

## Evidence

- RESULT carry: `review_carry.py da591ca2f0 efbbad0e0` printed `FRESH-REVIEW`. The reason it gave is that 7c927f420 resolves `tests/golden/claimed_drift.txt` to something other than the union of its parents or the driver's output. The delta is three merges: 7dde618a5 (`ci: merge main`, bot), 7c927f420 (merges origin/main 44bcd60824) and efbbad0e0 (its tree equals 7c927f420's). No branch-authored commit is added.
- RESULT merge resolutions (`ev/remerge_diffs.txt`, `git show --remerge-diff`). 7dde618a5 had no hand resolution: `LEDGER-MERGE: resolved` on `tests/structure_budgets.json` and `tests/closures.json`. In 7c927f420 the driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`, because main's v10.2.5 stamp moved `claims-for:` from 10.2.4 to 10.2.5. The hand resolution keeps main's header, `claims-for: 10.2.5` (equal to `VERSION`), and main's five R11-SEAM-product-text buffer-label claims. It then appends the PR's one `coord_all_features` wood-cost line. No other path needed a hand resolution.
- RESULT claims: `env_drift.py --all 44bcd60824` printed `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`, rc 0 (`ev/env_drift.txt`). Main's four other buffer-label claims are byte-identical to the merge base, so they are inherited from main, not this branch's. The three-dot claim-file diff is the PR's single `coord_all_features` line (`ev/claims_version_diff.txt`). The refused claim merge is therefore resolved correctly: every moved fixture is claimed, and the branch's own claim moved.
- RESULT PR's own production diff unchanged: the `-U0` +/- lines of the three-dot diff over `custom_components/` and `www/` are byte-identical at da591ca2f0 (base d6da72aa8c) and at this head (base 44bcd60824), 333 lines each (`ev/own_diff_delta.txt` is empty).
- RESULT widening assessed, not applied. Main's delta touches three files the PR also edits:
  - `coordinator.py`: main adds `house_level`, room-list stand-ins and the learners' room gating.
  - `sensor.py`: docstrings of the indoor and upper-floor sensors.
  - `www/heatpump-optimizer-card.js`: STRINGS keys, setup slot labels and health-input labels.

  The PR's hunks are the wood fuel line, the savings sensor attributes, and the card's receipt and wood rows (`_planned_fuel_sek` / `fuel_cost`, `MonthlySavingsSensor`, `receiptHtml`). They share no symbol with main's hunks and merged textually clean. No reviewed code is put at a non-obvious risk CI would not detect, so the scope stays the delta.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (13 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT targeted mutant (mine): I dropped `savings_sek is None or` from `ledger.savings_pct`'s guard in a separate worktree at this head. `tests/features_surface.py` then went red, rc 1, with `TypeError: unsupported operand type(s) for /: 'NoneType' and 'float'`: a row that states no saving reaches the percentage. This is the reason the fix states (`ev/mutant_savings_pct.txt`), and the worktree was removed afterwards. Otherwise the mutation proof is carried from earlier rounds, because no production line of the PR moved.
- RESULT harness: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head printed `RESULT summary: 0 failed []`, rc 0 (`ev/harness_head.txt`). This is the group's own harness; no separate finder's harness exists for this owner-ruling group.
- RESULT kernels: `cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, rc 0 (`ev/kernels_full.txt`; at least `ALL 635 FEATURE CHECKS (surface) PASSED`).
- RESULT structure: `tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure.txt`). The raises against the merge base keep their sizes: `class_excess_loc` 16929 -> 16974 (+45) and `module_excess_loc` 21479 -> 21517 (+38) (`ev/budgets_diff.txt`). These are the same increments as at the reviewed head (+45, +38); only main's base moved. The delta adds no production line, so it creates no new raise payment.
- VERSION, the manifest, `RELEASE_NOTES.md` and `card_claimed_drift.txt` have no three-dot diff (`ev/claims_version_diff.txt` holds only the claim line).
- `git merge-tree --write-tree origin/main efbbad0e0` against origin/main 44bcd60824 exited 0 (`ev/merge_tree.txt`). The head is 0 commits behind main.
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current (`ev/roles_diff.txt`).
- CI: classify RED (above). The other reds are `budget-raise-gate` (the owner's approval, owed at this head) and `tests / nightly-status`. When classify printed RED, `tests / closures`, `coverage`, `fast (3.14, 3/4)`, `mutation` and `replay` were still in progress (`ev/check_runs.txt`). The owed-reds set is `ev/owed_reds.txt`.
- Previous verdict's findings: its one finding (review_packet head-read 403, instrument friction) was dismissed paperwork, not code. It recurs this round (below).
- D12: the delta is main-merge resolutions with no new behaviour, so it reaches no new axis. The matrix stands as reviewed at 900316db8982.

## Findings

- Instrument friction, repeated for the fifth round: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify` read the head over REST. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head
- Main is red at 44bcd60824: `tests/guard_pins.py` (KeyError 'Buffer tank: 35 L', #4146's pins against #4196's label), `owner_only_channel.py`'s SCOPES null arm and `check_scopes.py --self-test` all fail there. Every open PR merging this main inherits the reds. Carry: dismissed: main's own red, the orchestrator's to repair on main (gate red on main's push run at 44bcd60824); not this PR's diff
- `merge_train.py classify --pr 4067` labels the two instrument-self-tests steps `INTRODUCED`, but both fail identically at this PR's merge base 44bcd60824. Classify compared them against a baseline that is not main's current tip. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the reproduction at the merge base is in ev/red_repro.txt
