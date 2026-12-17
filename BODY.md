R11-DOCS-TRUTH-AUDIT, early start (owner order 2026-12-17T06:15Z): the user docs, blueprints and README checked against the code at current `origin/main`, every confirmed false or stale claim corrected, and the `.storage` file list given a census it cannot drift from. Design `design/r11-docs-truth-audit` at `233b39c589`.

Four read-only audit agents each read one slice of the corpus against the code, as the design's §3.3 sets out: A `README.md`; B `docs/configuration.md`; C `docs/how-it-works.md`, `docs/heat-curve.md`, `docs/ecl110.md`, `docs/automations.md` and the five blueprints; D `docs/dashboard-card.md`, `docs/setup.md`, `docs/architecture.md`, `docs/CONTRIBUTING.md`, `DISCLAIMER.md`, `ROADMAP.md` and `docs/index.html`. They reported 25 claims. The fixer re-read each against the cited code before editing it. 23 were corrected, the setup-flow figure is carried (see Forward-carry), and the `architecture.md` switch-row item is answered below.

## Head

`e6953d4ca26dc5a27fed04b095d33c39b572f2a5` is the head measured: the merge commit `2aa9ebf92a` and two repair commits on it. It is a merge of `origin/main` `99d5cea938` (past v10.4.16: #4298, #4321, #4325, #4326, #4329) into `8f60f0ab1b`, measured on that main tip (2026-12-17, `date -u` at the merge). The resolution delta, for the reviewer (`git diff 8f60f0ab1b..HEAD` minus main's own changes, `git diff 99d5cea938..HEAD -- README.md docs/ tests/entities.py tests/doc_claims.py dev/audit/rounds/round4/D6/`):

- **Conflicts.** `README.md` Removal and `docs/dashboard-card.md` YAML example: both sides unioned. This PR's 21-store list keeps main's integration-wide `heatpump_optimizer_scenario_offer` sentence, and the YAML example keeps main's `show_scenario_savings` beside this PR's `currency` comment. `dev/audit/rounds/round4/D6/claims.py` RESULT block: neither side. The merged tree's run prints `config_defaults_compared=104` and `config_ranges_compared=111`, and the header carries those. `claims.json`/`claims.md` are that run's regenerated output.
- **The `.storage` census and main's integration-wide store.** Main registered `scenario_offer` in `store.DOMAINS` (22 domains), so the three checks that compared the README's per-entry count with `len(store.DOMAINS)` all read 22 against the README's 21: D6 `C83`, `tests/entities.py` ("the README's per-entry store-file count is the census"), and `tests/doc_claims.py` `store_domains`. The sentence counts the files *each entry* keeps, and 21 is true. All three now read `set(store.DOMAINS) - {"scenario_offer"}`, the set `C82` and the entities name check already read. The alternative not taken was a production per-entry/integration-wide marker in `store.py`. It would be a `custom_components/` diff with a D12 matrix, outside a merge-main task, and three readers already share the one exclusion. The body's earlier forecast, "Once it is registered, the count becomes 22", is withdrawn: 22 would count a file no entry keeps.
- **Re-verified claims this PR's audit made, false on the merged tree.** `README.md` listed `_off_restore` among the files "left behind". `async_remove_entry` calls `off_restore.async_forget`, which removes that store (`store.async_remove()`) after logging any value still to set by hand. The README now says so. This was already false at `8f60f0ab`, where `__init__.py` calls `restore_mod.async_forget` too.
- **Sentences main added, re-verified against the merged tree.** True: the setup-flow menu and mermaid figure (`config_flow.async_step_finish_setup`, `assistant_flow.ai_task_available`); "menu of 29 pages — 27 with fields plus two read-only" (`_OPTION_PAGES` has 29 `_P` rows, `setup_overview` and `all_settings` read-only); the AI Task privacy note (`AI_TASK_TIMEOUT_SECONDS = 60`, one `generate_data` call, early return with no entity); the `show_scenario_savings` row (`scenarioShown`, `editorHasScenarioSavings`); the Show-scenario chip, the sixth column, per-card `localStorage` and the disclaimer below the table. Corrected, each with its evidence:
  - `docs/dashboard-card.md`. Main said months over at least 50% carry a *partial* badge. The card draws it only for `cov >= 0.5 && cov < 1.0`, so a fully covered month has none. An under-50% month shows a dash, because `scenario_savings.py` nulls the figure under `MIN_SCENARIO_COVERAGE = 0.5`; it does not show *other scenario*, which marks only `scenario_other_basis`. The status banner (`scenarioBannerHtml`) is rendered above the table, after the receipt, not above the page.
  - `README.md` repair list. Main said the ha-nuclear-whatif repair is "raised once". `scenario_offer`'s start-up raise is gated only on the persisted answer flags (`install_declined`, `connect_declined`, `connect_offered`), which only an answer writes, so an unanswered offer is raised again at each start.
  - `docs/setup.md`. "Up to four answers" became false when main added "AI setup assistant with an AI Task entity". The menu has up to five, the two assistant entries and Quick setup only until the house is described (`config_flow.py`, `qs = {} if CONF_BUILDING_STRUCTURE in self._data`).

The pre-merge record follows, unchanged. It describes `efa4c40592`, measured on `origin/main` `173db73555`.

Repairs, by owning seam:
- **`.storage` census** (design §2.1, §3.2). `README.md` Removal said "thirteen files" and listed 13 suffixes. `store.DOMAINS` registers 21. The README now lists all 21, including the eight it omitted: `pump_duty`, `duty_switch`, `off_restore`, `notifier`, `slab_state`, `room_history`, `fault_log` and `debug`. Each carries its purpose and any write condition, read from its owning module. The count now reads `in 21 files under .storage/`, on one line.
  - `tests/entities.py` takes its census from `store.DOMAINS`. The old holder walk is kept as the registry's own null control: every key the walk builds must be registered. The check also asserts the digit count and the `heatpump_optimizer_scenario_offer` presence rule.
  - `tests/doc_claims.py` gains the `.storage` prose-count shape and a `store_domains` tree fact.
  - D6 `C82`/`C83` (`dev/audit/rounds/round4/D6/claims.py`) read `store.DOMAINS` in place of the five-module regex. `C83` parses digits. `claims.json` and `claims.md` are regenerated.
- **Privacy** (design §2.2). `README.md` and `docs/dashboard-card.md` now name `device_tracker.*` among the redacted ids, as `const.PRIVATE_ENTITY_ID` does.
- **Blueprints** (design §2.3).
  - `notify_wood_cheaper_window.yaml` now says the lead time is on the "Heating system and heat storage" page, where `config_flow` places `CONF_WOOD_LIGHTING_LEAD_MINUTES` (step `building`).
  - `charge_ev_from_grid_headroom.yaml` and `docs/automations.md` now say Cost Power Headroom is disabled by default (`sensor.py`, `_attr_entity_registry_enabled_default = False`).
  - `notify_on_manual_plan.yaml` and `docs/automations.md` now say `manual_override` is null when no override is active, not absent. `sensor.py` always publishes the key.
- **README**
  - The seven conditional entities are named: three room sensors, Pump Duty Step, and Second Heat Source with its two switches. The README had said every entity exists on every install.
  - A press on Run System Identification is refused with an error (`button.py`, `ServiceValidationError`). The README had said it only logs.
  - Pump duty control is described as a write path.
  - Hot-water step: the "The house has a hot water tank" toggle is described, off by default.
  - `restore_learned_snapshot` `source: refit` is documented.
  - Prices come from Tibber or a price sensor.
  - The card resource is registered automatically only in storage mode (`frontend.py`).
  - `docs/index.html` quotes the corrected README sentence, as its `data-src` check requires.
- **`docs/configuration.md`**
  - The Swedish DSO choices are Ellevio and Göteborg Energi only (`grid_fee.SWEDEN_CATALOG`).
  - House thermal mass is hidden on two zones (`when=_single_zone`).
  - Setup-step cross-references now point to 5 and 7.
  - The learner-defaults sentence now matches `const`: the price prior is on.
  - The `restore_learned_snapshot` `source` field is documented.
  - "Tank heat loss (learned)" now matches the UI label.
- **`docs/how-it-works.md`**: the Run System Identification refusal is described.
- **`docs/dashboard-card.md`**
  - The currency precedence order is now the one the card's `currency()` resolver uses.
  - The outdoor series is drawn solid.
  - The editor has a "Show the boost controls" toggle.
- **`docs/setup.md`**: the finish menu has up to four answers (`config_flow.async_step_finish_setup`).
- **`docs/architecture.md`**
  - The button row now names the power-response sweep. The switch row is left as it was: `tests/entities.py` ("architecture.md's switch.py names every entity it constructs") reads it as exactly the unconditional set. The two hybrid switches are named in the README's conditional-entity sentence.
  - The claim that one more module touches `homeassistant` inside a single function is deleted. The tree has none: `tree_count_facts()` gives `modules=124`, `modules_importing_homeassistant=43` and `modules_free_of_homeassistant=81`, and 43 + 81 = 124.
- **`ROADMAP.md`**: room-level history already ships (`room_history.py`). What is missing is learning from it.

Delta pass after the open after-groups merge. These are the docs sections each still-open predecessor touches, read from the PR file lists via `gh api repos/tvofi/heatpump_optimizer/pulls/<n>/files`. The final pass re-checks only these:
- #4295 (hybrid source p4): no docs files.
- #4298 (owner scenario savings):
  - `README.md` Removal, at hunk `-413`. It adds `heatpump_optimizer_scenario_offer`. The new entities check and `C82` already require that name exactly when `"scenario_offer" in store.DOMAINS`. Once it is registered, the count becomes 22.
  - `README.md` "Changing settings after setup", "Heat-curve control" and the reading list at `-958`.
  - `docs/architecture.md` module map (`-120`, `-169`, `-317`, `-340`).
  - `docs/configuration.md` `-6`, `-54`, `-311`, `-353`, `-1527` (transfer fees).
  - `docs/dashboard-card.md` `-737`, `-1141`, `-1170`: the currency row this PR also edits.
  - `docs/setup.md` "Screen 2 · Optional sensors" and `-313`.
- #4301 (wood masonry heater part 1, and later part 2):
  - `README.md` Removal (`-397`, `-411`).
  - `dev/audit/config/supported_installs.json`.
  - `docs/architecture.md` `-213`.
  - `docs/configuration.md` `-1256`.
  - `docs/how-it-works.md` "Away and holiday mode" (`-1005`).
- #4321 (topology role slots): `docs/configuration.md` `-1807`.
- #4324 (options-flow consolidation):
  - `README.md` `-515`, `-548`, `-724`, `-959`.
  - `docs/architecture.md` `-120`.
  - `docs/configuration.md` `-6`, `-208`, `-311`, `-428`, `-522`, `-1405`, `-1566`.
  - `docs/dashboard-card.md` `-797`, `-952`.
  - `docs/heat-curve.md` "Options".
  - `docs/how-it-works.md` `-793`, `-1271`: the sysid sentence this PR also edits.
  - `docs/index.html` `-563`.
  - `docs/setup.md` `-182`, `-316`, `-326`.
  - Every options-page path named in this PR's corrections ("Heating system and heat storage", "Heat pump telemetry", "Advanced settings → Self-learning and diagnostics").
- #4325 (AI setup assistant p3):
  - `README.md` privacy list (`-1146`).
  - `docs/configuration.md` `-85`, `-149`, `-354`, `-1562`, `-1712`, `-1896`.
  - `docs/setup.md` finish menu (`-172`): the sentence this PR also edits.
- Two-tank, process view, two-zone learner part 2 and zero-power builds T3 have no open PR (`gh api 'repos/tvofi/heatpump_optimizer/pulls?state=open'`, 6 open). Their docs sections are unknown until a PR exists.

## Mutation proof

The diff adds no production line. The killing checks are the three census checks, and each was run against the defect it guards:
- **The fix reverted.** At the first commit, the README still said "thirteen files" with 13 suffixes. `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/entities.py` printed `FAIL the store files it says are left under .storage are exactly the ones the store registers` (documented 13, code keeps 21) and `FAIL the README's store-file count is the census, not a carried word [census is 21, README does not say 'in 21 files']`.
- **Planted count.** In a `git archive` copy of the head, line 400 of the README was changed to `in 99 files under .storage/`:
  - `tests/doc_claims.py` printed `FAIL every count of a tree-measurable set the reader corpus states is the tree's ... [README.md:405 store_domains: documented=99 measured=21]`.
  - `dev/audit/rounds/round4/D6/claims.py` printed `FALSE C83 README.md:Removal: the count in that sentence is 99`.

## Null control

At `origin/main` `173db73555`:
- `README.md` says "thirteen files" and lists 13 of the 21 suffixes `store.DOMAINS` registers. Printed by `python3 -c 'import sys;sys.path[:0]=["tests/hastub","custom_components"];from heatpump_optimizer import store;print(len(store.DOMAINS))'`, which gives `21`.
- `tests/entities.py` passes on main because its census walked only the 13 stores the coordinator binds. The new registry-subset check still passes at the head, which shows that walk's keys are all registered.

## Figures

At the merge head, on `origin/main` `99d5cea938`:
- D6 `claims.py` (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`) prints `claims_true=123`, `claims_false=0`, `claims_unverifiable=2`, `config_defaults_compared=104` and `config_ranges_compared=111`. Null control: the same run on the merged tree before the `C83` repair printed `claims_false=1` with `FALSE C83 README.md:Removal: the count in that sentence is 21` (expected `len(store.DOMAINS)` = 22).
- `tests/doc_claims.py` exits 0, `derived:` line `store_domains=21` (`modules=126`, `options_pages=29`, `editable_options_pages=27`). Null control: before the repair, the merged tree printed `1 of 473 checks FAILED` with `[README.md:405 store_domains: documented=21 measured=22]`.
- `tests/entities.py` on the merged tree before the repair: `1 of 3137 ENTITY CHECKS FAILED`, the one being `the README's store-file count is the census, not a carried word [census is 22, README does not say 'in 22 files']`. At the head `e6953d4ca2`: `ALL 3137 ENTITY CHECKS PASSED`.
- `python3 -c 'import sys;sys.path[:0]=["tests/hastub","custom_components"];from heatpump_optimizer import store;d=set(store.DOMAINS);print(len(d),len(d-{"scenario_offer"}))'` prints `22 21`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `vacuous_probe.py --head WORKTREE`: `PASS -- 0 changed production file(s)`. `tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` reports `MODE: SCOPED -- 8 script(s) run, 34 scoped out`. Run at the head, each exit 0: `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/md_tables.mjs`, `tests/plan_view.py`, `tests/card_drift.mjs` and `tests/wood_advisor.py`. `tests/features.py`, which the scope also selects, is left to CI.
- `git diff --name-only $(git merge-base origin/main HEAD) HEAD` lists 18 files, none under `custom_components/`.

Pre-merge figures, at `efa4c40592` on `173db73555`:
- `store_domains=21`: `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`, its `derived:` line.
- `C82`/`C83` true, documented 21 and measured 21: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`.
- D6 `config_defaults_compared` 98 -> 100 and `config_ranges_compared` 105 -> 107: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`, run at `origin/main` (98, 105) and at the head (100, 107). The two added rows are the "Tank heat loss (learned)" rows, which match their UI label after this diff. The header in `claims.py` is updated, and `tests/harness_headers.py` passes 112 of 112.
- Local runs at the head, each exit 0: `tests/entities.py` (3115 checks), `tests/doc_claims.py` (473), `tests/md_tables.mjs`, `tests/structure.py`, `tests/harness_headers.py`, `tests/plan_view.py`, `tests/wood_advisor.py`, `tests/card_drift.mjs`. `tests/features.py`, which the scope also selects, is left to CI.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` reports `MODE: SCOPED -- 8 script(s) run, 34 scoped out`.

## Red checks

Read at the PR's current head `8f60f0ab1b`, against `merge_train.py owed-reds`:
- `tests / coverage-ratchet` (job 154213679741) failed with `config_flow.py coverage 94.64 % >= 100.0 %` and five modules below 95 % (`hybrid_source.py 48.04 %`, `pv.py 56.92 %` and others). In the same run, `tests / coverage`, whose artifact the ratchet grades, concluded `cancelled`. The ratchet graded a partial measurement. At the merge base `173db73555`, `tests / coverage` and `tests / coverage-ratchet` are both `success`. This diff changes no file under `custom_components/` (18 files, 0 production), so it cannot move a module's coverage. Not this PR's; the merge head re-runs it.
- `gate` is red at `8f60f0ab1b` because it judged while that head's CI run 50010416508 was still in progress, and because of the `coverage-ratchet` above. No check it fans in failed on this PR's account.
- `pr-contract` was red at `8f60f0ab1b`. This body is re-pushed for the merge head, and the relay re-runs the contract.
- `code-scanning alert 78/80/81/82 (py/redos)` are open on `refs/heads/main` at `tools/audit/seat/seat_gen.py:36`, `tests/entities.py` and `dev/audit/rounds/round4/D11/standards_scorecard.py:114`. This diff adds no regex at those sites, so they are not its.
- `tests / nightly-status` is red and is not in the `merge_train.py owed-reds` set, so it blocks nothing (defect-root-cause.md).

## Forward-carry

- The setup-flow mermaid figure (`README.md` image alt text and node `M`), carried earlier to #4325, is now true on the merged tree: main added both AI setup assistant entries to node `M` and the alt text. Carry: dismissed: resolved by #4325 on main
- Carry 0 (item e428384f, the screenshot refresh carried from r11-options-flow-consolidation): `docs/img/setup/03-menu.png` and the other carried setup and card PNGs are not recaptured here. They need the post-consolidation HA UI from #4324, which has not merged. They belong to the final delta pass of this group, which the approved design's §7 names. Carry: R11-DOCS-TRUTH-AUDIT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


