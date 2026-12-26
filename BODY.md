R12-OWNER-INSTALL-REPLAY: one command, `python3 tools/replay/install_replay.py`, replays every install of the register against a previous release (default: the newest tag). An exception to the instrument freeze, by the owner's order.

- `dev/audit/config/bundles.json` gains `described`: seven setups, one per issue number, configuration only, `true` for a mapped entity; `bundles` entries may carry an optional `unread` list of stored entry keys legitimately unread during replay (`install-1` lists the setup/UI/stubbed-solar keys). `issue-4242` sets `pump_duty_mode: control` with `heat_pump_duty_entity`, `heat_pump_switch_entity`, and `heat_pump_mode_entity`.
- Each described house becomes a synthetic house (made-up entities, settled start), passes the options flow's own validators, and runs through `tests/replay.py:run_fixture` on both trees. No second replay path.
- Seven days (plain, away, quiet hours, pump held off, grid fee, power tariff, own solar) at re-planning intervals of 30 and 120 minutes. Figures: plan price, missed hot water, rooms under and over, starts, from the newest plan of the window.
- `proved_row` applies the settings proof (`settings_proof_from`) to both `described_row` and `bundle_row`. NOT RUN with the reason: a refused configuration, a replay that raised, a stored key never read, or a solved value other than the stored one. A supplied `--bundle` whose settings are not read is refused by name and exits non-zero. SUSPECT: two houses with identical figures. NO EFFECT: a special day with the plain day's figures.

Limits of what it measures:
- No plant follows the plan; the made-up sensors stay put. The 30 and 120 minute arms end at different instants, so compare trees within one arm, not arms with each other.
- The install with a real bundle (`install-1`) is NOT RUN unless given `--bundle install-1=PATH`.
- A baseline without `plan_rows` (v11.0.0) is NOT RUN.
- The planted control named in the brief (`d12_no_worse/wrapped.py`) was not found in the tree; the self-test plants its own wrapped house and wrapped bundle.

Observed, not investigated:
- The two combi-tank setups (issue-3225, issue-4001) plan about 105 K·h of hot water below minimum on the plain day, identically on both trees.
- Quiet silent windows move no figure in any house; the power tariff moves none at the 30 minute interval.

## Head

58a1c10d0c072911b93a259113092c1e6f05e98d. Merged `origin/main` (`d8f38327b872`) and repaired both blocking findings from the round-1 review.

## Mutation proof

- Replacing `proved_row(...)` in `bundle_row` with `run_row(...)` lets a wrapped bundle pass with `rc=0` and default-house figures (`price=15.135 starts=2 | same`), failing `--self-test`'s `a wrongly stored (wrapped) bundle is refused by name and exits non-zero`.
- Replacing `return 1 if bad_bundles else 0` in `replay_all` with `return 0` prints `NOT RUN: settings not read: options was never read` with `rc=0`, failing `--self-test`'s `a wrongly stored (wrapped) bundle is refused by name and exits non-zero`.
- Without the probe's bulk-copy exclusion, `--self-test` failed `a wrongly stored (wrapped) house is refused` and `a misspelt key is refused`.
- A copy of the package with another comfort default reads `MOVED` (`a change to the package is seen across trees`).

## Null control

- `python3 tools/replay/install_replay.py --null --install issue-4242 --install issue-4239`: 28 rows `same`, 0 `MOVED`, 0 `SUSPECT` lines (`issue-4242` `plain@30`: `price=19.329 dhw_missed_kh=0.0 starts=5` vs `issue-4239` `plain@30`: `price=18.69 dhw_missed_kh=0.042 starts=8`).
- `python3 tools/replay/install_replay.py --null --install install-1 --bundle install-1=<wrapped>`: exits `1`, `install-1 recorded NOT RUN: settings not read: options was never read`; with `<misspelt>`: exits `1`, `install-1 recorded NOT RUN: settings not read: pv_peek_kw was never read`.

## Figures

- `python3 tools/replay/install_replay.py --self-test`: ALL 18 install replay checks PASSED (exit 0).
- `python3 tools/replay/install_replay.py --null --install issue-4242 --install issue-4239`: 28 `same`, 0 `MOVED`, 0 `SUSPECT` lines, 4 `NO EFFECT` lines (`quiet_hours@30`, `quiet_hours@120` for both).
- `python3 tools/audit/enumerate.py --self-test`: SELF-TEST passed (180 arms).
- `python3 tests/structure.py`: exit 0.
- `python3 tools/pr/ci_predict.py --base origin/main`: exit 0, `CI PREDICT: no closures, fast, governance or instrument red predicted against d8f38327b872`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
