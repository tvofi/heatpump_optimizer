# R12V-D5-1 Intake Re-verification

- Seat: `R12V-D5-1`
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Issues (30): `STILL_OPEN=30`, `FIXED=0`, `HARNESS_BROKEN=0`
- Sub-findings (270): `STILL_OPEN=262`, `FIXED=1`, `HARNESS_BROKEN=7`

Key deltas vs r12pre (`20d2f3a9`):
- `#4369` `D5-k2-41` FIXED (`settings_gap=0`; issue remains `STILL_OPEN` via `D5-k1-3` `ui_label_absent=5`).
- `#4367` narrowed (`doc_count_contradictions` 3->1); `#4368` narrowed (`misplaced_fields_total` 8->4); `#4379` grew (`long_sentences` 229->235).
- Shipped harness breakage (inside otherwise `STILL_OPEN` bundles): `D5-k2-20` (`#4393`, stale line `:3845` vs `:3851`), `D5-k3-123` (`#4394`, `PLATFORMS` moved to `__init__.py`), `D5-k3-172..176` (`#4395`, missing `chunks/c7_units.tsv`).
- `D5-k1-34` (`#4393`) re-run per subcommand (13/13 `rc=0`).
- Artifacts: `REVERIFY-REPORT.json`, `REVERIFY-REPORT.md` on `refs/heads/handoff/audit-r12-reverify-r12v-d5-1`.
