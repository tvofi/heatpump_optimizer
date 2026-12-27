Record the canonical Round 12 round-end proposal triage batch (`P849`-`P868`) in `dev/programme/triage/r12-roundend.md` under `dev/governance/roles/proposal-triage.md` (decision 0015) and the 2026-12-26 owner ruling in `dev/programme/RULINGS.md`.

Summary of rulings (20 deduplicated entries, continuing after `r11-roundend.md` max label `P848`):
- `ACCEPT` (4, all size S, `gates_finders: false`, with self-contained implementation specs in `## Plan`):
  - `P849` -> `R12-PROP-OVERSIZED-CLOSURE-HINT` (`tools/pr/ci_predict.py`, `tools/pr/prepr.sh`; threshold from `tests/gate_lock.py` `LEASE_SECONDS = 1800`)
  - `P850` -> `R12-PROP-RETIRE-ABSORB-REVIEW` (`tools/audit/seat/bus.sh`, `dev/governance/roles/fix-review.md`; fallback `tools/audit/seat/selftest_absorb.py`; sequence after open PR `#4955`)
  - `P851` -> `R12-PROP-RETIRE-CHAINS` (`tools/audit/seat/merge_pr.sh` `posted-verdict` guard; `merge_train.py` already has 0 chain-merge modes; `agy_cloud_admin_merge.py` already enforces newest App verdict)
  - `P852` -> `R12-PROP-UNIT-SCALE-BARRIER` (`tests/features_inputs.py`, `dev/audit/config/bugclasses.json`; avoids frozen `tests/features.py`)
- `DUPLICATE` (`REJECT`, 1): `P867` (already-built R11 `ACCEPT`s, resolved `P827` friction keys, promoted owner orders `R12-OWNER-INSTALL-REPLAY` and `R12-OWNER-RELEASE-SPEED`).
- `REFUSE` (15): `REJECT` (3: `P861`, `P863`, `P864`), `DEFER` (7: `P853`, `P854`, `P857`, `P858`, `P859`, `P860`, `P862`), `LOG` (5: `P855`, `P856`, `P865`, `P866`, `P868`).

Verification corrections made against `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2` and `origin/handoff/audit-r12-roster` `b6b4b63c0a688f442d2d06e296ba940fc5176cf2` (from pre-triage probe `1e9860218bb6a030e182a6f8e045131566395b73`):
- Used `## P849:`-`## P868:` and bare `Verdict: ACCEPT|REJECT|DEFER|LOG` lines so `tools/audit/seat/roster_edit.py` parses every citation.
- Updated roster snapshot `089bf39df7 -> b6b4b63c0a` and recorded open PR `#4955` overlap on `dev/governance/roles/fix-review.md`.
- Anchored `P849` to `tests/gate_lock.py` `LEASE_SECONDS`, pinpointed `P850` fail-closed `bus.sh` PR metadata check and `P851` `merge_pr.sh` `posted-verdict` edge, clarified `tests/ci_budgets.json` lists `tests/features_inputs.py` only in its historical `reason` string, and re-measured `inert_closure_violations()`.

## Head

`81a6fb7a10ad02f272dd26f6e4248f1d13116002` (base `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`, read 2026-12-27T13:11Z)

## Mutation proof

n/a: documentation-only triage record (`dev/programme/triage/r12-roundend.md`, `INERT` in `tests/closure.py`); no production or instrument code modified. Negative check on the record's parser contract confirmed `roster_edit.RULING_CITE_RE` matches `triage: dev/programme/triage/r12-roundend.md#P849` and rejects `triage: dev/programme/triage/r12-roundend.md#P-R12-01`, and `roster_edit.VERDICT_LINE_RE` matches `Verdict: ACCEPT` and rejects `Verdict: **ACCEPT**` (`NEG_CONTROL_OK`).

## Null control

`origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) has no `dev/programme/triage/r12-roundend.md` (`git ls-tree --name-only HEAD dev/programme/triage/ | grep -v s6-batch` lists 7 prior files). Checks at `81a6fb7a10ad02f272dd26f6e4248f1d13116002`:
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (115 counting rules hold, 25 ratchet checks `ok`)
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 394 line(s) added since 5058e9d1086f judged, 0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`
- `python3 tests/closure.py select --diff 5058e9d1086f91df5e33afec140ce3120f1197e2`: `MODE: SCOPED -- 0 script(s) run, 44 scoped out.`
- `node tools/policy/brief_lint.mjs`: only reads `wave-*-groups.json` and `carry-*.json` (not `dev/programme/triage/*.md`); no roster or carry file is modified in this diff.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
