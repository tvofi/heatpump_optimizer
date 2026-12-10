Fix review: merge b8f7b894cd825115c14cc2a8ee979980d6032c48

bus-nonce: 2b9cdad37b2e0643c3a4f5abe7991d26
pending-ci: gate

Note: stale-figure: the body's `## Mutation proof` PROOF for the wood settlement revert names `coordinator.py:9894`, and main's 1f968557c/b8f7b894c merges moved it to 9893 (main deleted a blank line at coordinator.py:6607); `vacuous_probe.py` therefore prints `C LINE-REVERT UNMEASURED: coordinator.py:9893`. I re-measured that exact spec at this head and it is killed (Evidence), so the line is answered in substance and is paperwork, not a mutation-vacuous block. Carry: dismissed: re-measured killed at this head in ev/mutant_9893.txt; the body's line number is a merge shift

## Evidence

- Round: the tenth fix-review verdict on #4067, a later round over the reviewed head efbbad0e09f5efc9de6729406cc9a43186d079c2. The packet's `## Review scope` reads `delta`. The head is b8f7b894cd825115c14cc2a8ee979980d6032c48, the live head per the REST pulls API (`ev/HEAD.txt`).
- RESULT carry: `review_carry.py efbbad0e0 b8f7b894c` printed `FRESH-REVIEW`. The reason it gave is that 0f790d543 hand-resolves `tests/golden/claimed_drift.txt` (`ev/review_carry.txt`). The delta is three merges of main: 0f790d543, 1f968557c and b8f7b894c. No branch-authored commit is added.
- RESULT merge resolutions (`ev/remerge_diffs.txt`). In 0f790d543 the driver printed `LEDGER-MERGE: resolved` on `tests/structure_budgets.json` and `tests/closures.json`, and `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`.
  - Why it refused: main's v10.2.6 stamp emptied the claim list, while the branch still carried main's five inherited R11-SEAM-product-text buffer-label claims.
  - The hand resolution drops those five and keeps only the PR's own `coord_all_features` wood-cost line, under `claims-for: 10.2.6`, which equals `VERSION`.
  - 1f968557c and b8f7b894c have no hand resolution.
- RESULT claims: `env_drift.py --all d30c3c1c4c` at the head printed `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`, rc 0 (`ev/env_drift.txt`). The three-dot claim-file diff is that single line (`ev/claims_version_diff.txt`). Every moved fixture is claimed and every claim moved.
- RESULT PR's own production diff unchanged: the `-U0` +/- lines of the three-dot diff over `custom_components/` and `www/` match byte for byte at efbbad0e0 (base 44bcd60824) and at this head (base d30c3c1c4c), 333 lines each (`ev/own_diff_delta.txt` is empty).
- RESULT widening assessed, not applied. Main's production delta is:
  - a deleted blank line at coordinator.py:6607;
  - the 10.2.6 version strings in `manifest.json` and the card's `CARD_VERSION`;
  - `duty_legs.py`'s hot-water leg cut (`ev/delta_prod_diff.txt`).

  None of these touches the PR's wood fuel line, savings sensor attributes or card receipt rows. No reviewed code is at a non-obvious risk CI would not detect, so the scope stays the delta.
- RESULT vacuous probe (round note) at this head against d30c3c1c4c: `rule A 0, B 0, C 1 (13 line revert(s), 0 hand-owed)`. The one C line is coordinator.py:9893 (`ev/vacuous_probe.txt`).
- RESULT targeted mutant (mine): `mutant_run.py --probe --in-place --diff d30c3c1c4c...HEAD --spec <the 9893 LINE_REVERT from --spec-out> --cmd 'python3 tests/features_surface.py'` ran in a separate worktree at the head. It printed `PROOF coordinator.py:9893:LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`, rc 0 (`ev/mutant_9893.txt`). Otherwise the mutation proof is carried from earlier rounds, because no production line of the PR moved.
- RESULT harness: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head printed `RESULT summary: 0 failed []`, rc 0 (`ev/harness_head.txt`). This is the group's own harness; no separate finder's harness exists for this owner-ruling group (packet: `Finder's harness: none named`).
- RESULT kernels: `cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, rc 0 (`ev/kernels.txt`).
- RESULT structure: `tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure.txt`). The raises against the merge base keep their sizes: `class_excess_loc` 16928 -> 16973 (+45) and `module_excess_loc` 21478 -> 21516 (+38) (`ev/budgets_diff.txt`). These are the same increments as at the reviewed heads; the delta adds no production line, so it creates no new raise payment.
- VERSION, the manifest, `RELEASE_NOTES.md` and `card_claimed_drift.txt` have no three-dot diff (`ev/claims_version_stat.txt`).
- `git merge-tree --write-tree origin/main b8f7b894c` against origin/main d30c3c1c4c exited 0 (`ev/merge_tree.txt`). The head is 0 commits behind main.
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current (`ev/roles_diff.txt`).
- Previous verdict's findings, each resolved by main:
  - The `tests/guard_pins.py` KeyError is fixed by #4210, which is in this head.
  - The instrument-self-test reds are main's. Their state at this head is read from classify below.
  - The instrument friction recurs (Findings).
- D12: the delta is main merges with no new behaviour from this PR, so it reaches no new axis. The matrix stands as reviewed at 900316db8982.
- CI: `merge_train.py classify b8f7b894c --pr 4067` was polled from 04:39 to 05:10 UTC at 90 s intervals. Every run exited 3 and printed `WAIT b8f7b894cd825115c14cc2a8ee979980d6032c48 pending: gate red: none` (`ev/classify.txt`). At the last REST read (`ev/check_runs.txt`), 13 check runs had succeeded and 13 were queued or in progress. Two had failed:
  - `budget-raise-gate`: the owner's approval of the `class_excess_loc`/`module_excess_loc` raise, which follows this verdict.
  - `tests / nightly-status`: outside the owed-reds set, so it is neither answered nor a block. The verdict therefore carries `pending-ci: gate`. The owed-reds set is `ev/owed_reds.txt`. Whether main's instrument-self-test reds recur at this head is left to the relay's CI read.

## Findings

- Instrument friction, repeated for the sixth round: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify` read the head over REST. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head
