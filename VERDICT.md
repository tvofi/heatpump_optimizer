Fix review: merge 8e8b6c7a3add3a46ba4126616749050661aa0e40
Note: ci-pending: tests / coverage remained in_progress at verdict write; gate merge on its completion (all fast shards, browser, mutation, closures, typing, hassfest, validate-hacs, arch-score, budget-raise-gate, CodeQL, and governance jobs passed).
Note: runner-adaptation: D4-k3 m3_look.mjs was run with a local 1-line header substitution (path.dirname(fileURLToPath(import.meta.url)) -> __dirname) so Round 11 processTopology resolves tests/ when staged beside HPO_PLANDATA.

PR: #4806 (`fix/r12-seam-card-visual`, round 1)
Head: `8e8b6c7a3add3a46ba4126616749050661aa0e40` (re-read before publish; unchanged)
Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Group: `R12-SEAM-card-visual` (`ADR-R12-012`, `ADR-R12-029`)
Issues: #4414, #4415, #4419, #4420, #4421, #4427, #4429, #4741 (`R12-P9`)

## Summary

- Roles diff (`dev/governance/roles/` vs `origin/main`): empty.
- Merge-tree (`git merge-tree --write-tree origin/main HEAD`): exit 0 (`b8e54ef2bc23d4dfdb0e59b4aa86fb8e66da2075`).
- Version guard: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` untouched; `card_claimed_drift.txt` `claims-for: 11.0.0` matches `VERSION`.
- Drift & claims: `node tests/card_drift.mjs origin/main` -> `card_drift: 49 state(s) moved and claimed, 1 identical`. `tests/card_drift.mjs` `maxBuffer: 64 << 20` matches the card crossing Node's 1 MiB default at v11.0.0 (`1,114,050` bytes at base, `1,124,110` at head).
- Architecture & ratchet: `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` -> `Architecture score: dS +0.0000 NULL`; `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`.
- Mutation proof: CI `tests / mutation` passed (0 added Python lines). Executing the exact `R12-SEAM-card-visual` block of `tests/card.mjs` yields `0/15 ok, 15 FAIL` at base, `15/15 ok, 0 FAIL` at head, and `20/20 KILLED` across targeted JS mutations (see `evidence/mutation_and_checks.txt`).
- Finder harnesses at both ends (see `evidence/d4_k1_base_head.txt`, `evidence/d4_k2_base_head.txt`, `evidence/d4_k3_base_head.txt`):
  - `#4414`: `series_split 4 -> 0`, `lane_marks_below_3 2 -> 0` (`lane_groups=6`, min light `3.45`, min dark `3.74`).
  - `#4415`: `chip_active_below_4_5 4 -> 0`, `chip_active_min_ratio 2.63 -> 5.79` (dark `7.34`); banner light `rgb(251, 241, 222)` / `rgb(33, 33, 33)` (`14.37:1`), dark `rgb(53, 44, 26)` / `rgb(225, 225, 225)` (`10.52:1`).
  - `#4419`: `p1 238 -> 0`, `cells_with_p1 41 -> 0` (`100` cells).
  - `#4420`: `p1 12 -> 0`, `cells_with_p1 12 -> 0` (`36` cells); `fi` 40-char wrapped chip clears `2.82 px` gap and `7.41 px` bottom margin.
  - `#4421`: `outOfOrder 21 -> 0`, `cells_with_outOfOrder 12 -> 0`, `unreached=0`, `noRing=0`; extended 216-cell 6-language x 2-theme x 3-viewport grid reads `p1=0 outOfOrder=0 unreached=0 noRing=0`. Real Tab focuses `.setup-pipe` with `2px` focus ring and `pointer-events: none`; `Delete` removes the focused pipe and clicking `.layout-pipe-hit` removes the hit twin's edge.
  - `#4427`: `editor_fields_term_no_helper 13 -> 0`, `editor_label_raw_keys=0`, `editor_label_english_fallback=0`, `editor_roundtrip_rejects=0`; all 13 `editor.*_help` keys present across all 6 languages (`en,sv,de,fi,nb,da`).
  - `#4429`: `offscale_font_selectors 7 -> 0` (`856` text runs), `font_family_off_selectors 3 -> 0`.
- Class sweep (`#4741`, `R12-P9`, no `tools/audit/classes/p9*.py` enumerator per `ADR-R12-029`): 0 non-token colors across `HEALTH_CSS`, `RECEIPT_CSS`, `ASSISTANT_CSS`, `SCENARIO_SAVINGS_CSS`; 7 intentional SVG diagram literal `font-size` rules plus 2 `1em` headings and 0 HTML literal `px`/off-scale `em` sizes; retired literal lane hex count `3 -> 1` (only `CARD_TOKENS["--hpo-wood"]`).
- Null controls: `D4-k3` on `live_default,status_idle,wood_alert` (12 cells) and `1920x1080` `savings_page,advisor_page,no_plan_expanded` (6 cells) read all zeros.
- Red checks: `tests / nightly-status` is a non-required check grading `main` and is exempt under `defect-root-cause.md`.
- Forward-carry: `none` (`docs/img/card/` deferred to the TEXT group per `ADR-R12-012`).
