Fix review: merge 534d26267a065ffa8ce6522a1f40103e19ff28d0
pending-ci: gate

Round 3 delta fix review of `R12-OWNER-ASSISTANT-GUIDE` part 1a at `534d26267a065ffa8ce6522a1f40103e19ff28d0` (`refs/heads/handoff/r12-owner-assistant-guide-1a`; body `68c416c0f2fe3df972e9e387543f139d667caedf`; base `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`; prior verdict `ef49893874dba0c31ca9a9121ae8d4808b7fecd7`).

The prior blocking defect on `tests/golden/claimed_drift.txt` is resolved. The delta touches only `tests/golden/claimed_drift.txt`, the merge against `origin/main` is clean, all 20 active claims match real drift against `origin/main`, zero claims are stale, zero scenarios have unclaimed drift, and all seven omitted base claims (`coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`, `summer_dhw_only`) are verified byte-identical to `origin/main`.

## Delta verification (`8bc3ccc0dd` -> `534d26267a`)

- **Delta scope (`git diff --stat 8bc3ccc0dd890ca77448a4701cfa52f45a581b35..534d26267a065ffa8ce6522a1f40103e19ff28d0`)**: Touches only `tests/golden/claimed_drift.txt` (`1 file changed, 41 insertions(+), 1 deletion(-)`). Zero production, test-logic, translation, or doc files changed since `8bc3ccc0dd`.
- **Clean merge (`git merge-tree --write-tree origin/main HEAD`)**: Exit `0` (`d1fa62707aa37aa9ec7714f2dd07308275f24a31`).
- **Claims hygiene (`PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`)**: Exit `0` (`claims hygiene: origin/main ok`).
- **Full golden drift (`GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub python3 tests/golden.py`)**: Exit `0` (`NO UNCLAIMED DRIFT: 57 scenario(s) checked against d8f38327b87267b91f14ac81d5583ce166e986e0`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`):
  - All 20 claims in `tests/golden/claimed_drift.txt` matched (`CLAIMED`, 0 stale, 0 unclaimed): `config_flow` (28 leaves moved, with full inherited base description restored), `away_setback` (291), `cool_rainy_summer` (1), `dhw_cold_tank` (369), `horizon_48h` (961), `start_above_band` (383), `everything_on` (719), `shoulder_two_zone` (462), `tariff_plus_two_zone` (785), `valve_storage` (594), `valve_storage_flat_prices` (886, deduplicated), `valve_storage_low_target` (641), `valve_storage_small_tank` (806), `valve_storage_smart_write` (595), `valve_upper_direct_slab` (550), `winter_two_zone_dhw` (541), `winter_two_zone_no_dhw` (547), `wood_coil` (745), `wood_two_tank` (664), `wood_two_tank_smart_write` (733).
  - All 7 omitted base-claim scenarios are byte-identical (`ok`) against `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`, and `summer_dhw_only`.
  - The 8 active `# may-drift:` lines from `origin/main` (`capacity_tariff_15min`, `cycling_cost`, `direct_flow_carnot`, `flat_prices`, `fuse_guard`, `narrow_band`, `precip_snow`, `shoulder`) and the 11 suspended `# (R12-SEAM-solver-tank-credit suspends ...)` entries match coverage requirements alongside code-declared `confidence_margins` (`6 MAY-DRIFT SCENARIO(S) MOVED, plan only`, `3` did not move).
- **Protected files vs `origin/main`**: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main` (`11.3.1`).
- **Privacy (`ref_privacy.py`)**: `--check --ref 534d26267a065ffa8ce6522a1f40103e19ff28d0` (`38 file(s) with a push site, 14 guarded, 41329 line(s) added since d8f38327b872 judged, 0 refused`) and `guard --ref refs/heads/handoff/r12-owner-assistant-guide-1a --commits HEAD --over refs/remotes/origin/main` both exited `0`.

## Notes and carried items (non-blocking)

- **Carried open items from prior verdict / `BODY.md`**: `combi_store` migration test belongs with whichever of part 1a and `R12-OWNER-COMBI-LAYERED-P0` lands second (`Carry: R12-OWNER-COMBI-LAYERED-P0`); measuring `too_few_hours_since_change` frequency on recorded installs, confirming `heat_pump_max_outlet_temp = 57`, and verifying HA Core ignored-ID persistence for `persistent=False` repairs remain owed (`Carry: R12-OWNER-ASSISTANT-GUIDE`).
  Carry: R12-OWNER-ASSISTANT-GUIDE
- **CI autofixes expected once PR opens**: `tests / closures` (`setup_check.py`, `setup_history.py`, `setup_page.py` newly imported) and `tests / mutation` (`mutation-autofix` pins added sites on the PR).
  Carry: R12-OWNER-ASSISTANT-GUIDE
