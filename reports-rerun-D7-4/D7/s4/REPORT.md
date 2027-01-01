# D7-s4: architecture score (D7.M7), round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. All 160 cells measured; 50 hold at least one score site.

**Result.** Four prototype patches score dS **+21.8388**, admissible, with every counter on; reversed, they score 0.0000. That is 98% of the 30% share (22.2214) and 66% of the 150% bar (33.3321), so the bar is not met. +17.86 of it is finding 01 and +1.59 is a rename (finding 04).

The share is `ABOUT.md`'s: the sum of the 16 weights times log2(1/0.7). Seven scored metrics already read 0 and can pay nothing; a 30% fall of the counts that remain would pay 6.6174.

## Method

`arch_sites.py` lists every site and the vector; `arch_cells.py` counts sites per cell; `arch_delta.py` applies `patches/p[A-D].patch` to a private copy and scores it. The export carried five AppleDouble `._*.py` files that stop `vector.py`; the harnesses leave them out. The patches were written by helper sessions to this seat's design and read by the seat; the scores and the suite comparison are the seat's own.

| arm | counts | dS | admissible |
|---|---|---|---|
| A single owners in the zone physics | duplication 3 -> 0 | +17.8556 | yes |
| B named literal facts | literal 97 -> 28 | +1.7567 | yes |
| C typed records, public pin rule | params 6 -> 4, private 2 -> 0 | +2.0704 | yes |
| D card predicates | clones 38 -> 34, rules 12 -> 3 | +0.1561 | yes |
| all | | +21.8388 | yes |
| all, then reversed | | 0.0000 | NULL |

All arms are static counts: load does not move them.

## Suite

40 scripts of the tree's suite (tests/run.sh's list without env_drift, arch_score, arch_score_head, card_drift and harness_headers, which were not run) ran on both trees and are compared line by line in suite_compare.out. No behaviour check changes: golden.py's 428 lines are identical (it exits 1 on both trees, strict mode on this machine), and stress.py judges 55 of 55 scenarios' solver work against the baseline with none re-planned. One check newly fails: entities.py names mutation-ledger marks in the edited functions as stale, which a pull request re-anchors. structure.py exits 2 because three budgets improved and are not re-recorded. The other changed FAIL lines are the same check with another reading, or checks that need a merge base the baseline tree had none of. The first runs found two faults in the prototypes, both repaired: a sysid helper named `_refused`, which doc_claims.py reads as a raised translation key, and one untyped return (typing_ruler.py). After those two edits the scripts they reach were run again; features.py, features_plan.py, features_surface.py and entities.py were not. One stress.py run under load read winter/tariff+pv+cycle as 3.55 times cheaper than its record, over the 3.5 limit; run alone it passed on both trees.

A real pull request would also owe the structure budget re-record (three metrics improve) and new anchors for the mutation-ledger entries that quote `_pin_is_free`; other moved anchors were not checked. The patches change call spellings in five test files and drop two rows of `PARAMS_OVER_10_LEFT`; no expected value changes.

## Findings

### D7-s4-01 The slab-series conductance and one step's direct delivery are each written in several places

Two physics rules have no owner. A circuit's conductance through a slab (ua*k/(ua+k), 0 without one) is written in sysid._held_linear_terms, sysid._held_groups, valve_store._zone_balance and twice in valve_store._nzone_top_equilibrium, with the per-zone summing loop beside it; what bounds and records one step's direct delivery, and the state after a step, are written in the three _step_* functions of zone_physics. duplication_copies reads 3 (2 classes, 5 functions). A single-owner prototype (patches/pA.patch) takes it to 0, dS +17.8556, admissible. The adjacent-window copy of this metric in tests/structure.py reads 0 on the same tree, so the merge ratchet does not see it.

- Severity low, hygiene, class N-duplicated-rule
- Number: 3 copies; under the perturbation 0
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py A`
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE duplication' ; grep -n 'k_slab' custom_components/heatpump_optimizer/*.py`
- Fix scope: zone_groups owns the conductance rule, _PreparedPlant the step's limits and end state; float order kept. Leave the sites with the other guard (ua+k>0, out= a copy).

### D7-s4-02 69 of 97 repeated literal specs state one fact with no owner

literal_clone_copies reads 97 in 36 classes. For 26 of them the copies are one fact: the text selector (7 rows), the comfort day, night, start and end selectors (3 rows each), sysid's refusal results, name_match's temperature roles, const's Fahrenheit rows, defrost's bin counts, the store's emitter and pair domains and others. patches/pB.patch gives each one owner: 97 to 28, dS +1.7567, admissible. The 10 classes left coincide by value only, or have no natural owner module.

- Severity low, hygiene, class N-duplicated-rule
- Number: 97 copies; under the perturbation 28
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py B`
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE literal_clone'`
- Fix scope: The 26 classes of pB.patch. Not the 10 coincidental or ownerless ones.

### D7-s4-03 Two of six signatures over ten parameters carry one record as loose keywords

params_over_10 reads 6. In two of them the parameters are one record already: _build_result's seven hot-water figures travel as **plan.reported, an untyped mapping on _Solved, and rank_sensor_gaps takes ten house figures its caller builds as a TypedDict and unpacks. patches/pC.patch makes them the frozen types _DhwReport and GapProbe: 6 to 4, dS +0.4854 of the patch's +2.0704, admissible. The other four are named in the report with why they were left.

- Severity low, hygiene, class new
- Number: 6 functions; under the perturbation 4
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py C`
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE params'`
- Fix scope: Both records, their one production caller each, and the test call sites; no expected value changes.

### D7-s4-04 manual_plan's pin rule is shared by three modules under a private name

optimizer and dhw_planner both import manual_plan._pin_is_free, so private_cross_module reads 2: the name says the rule may change without them while seven reads in them depend on it. patches/pC.patch makes it public: 2 to 0, dS +1.5850 of the patch's +2.0704, admissible. It is a rename and moves no code: the gain is the counter's cheapest one and should not be read as an improvement in structure of that size.

- Severity low, hygiene, class new
- Number: 2 crossings; under the perturbation 0
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py C`
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE private_cross'`
- Fix scope: Rename, and re-anchor the mutation-ledger entries under tests/mutation_ledger/killed_by/ that quote the old name.

### D7-s4-05 The card spells its number, span and object tests at each use

card_rule_copies reads 12 and card_clone_copies 38. 'A finite number above x', 'two instants in order' and 'an object, not null' are written out where they are used, and the tile row's render signature and its drawing list the same four inputs separately, so an input added to one only would leave the row stale. patches/pD.patch gives them finiteAbove, isForwardSpan, isObject and headlineInputs: rule copies 12 to 3, clone copies 38 to 34, dS +0.1561, admissible. The other clone classes are call-and-guard boilerplate or shared parameter lists.

- Severity low, hygiene, class N-duplicated-rule
- Number: 12 copies; under the perturbation 3
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py D`
- Seams: `python3 -c "import sys;sys.path[:0]=['tools/audit'];from pathlib import Path;from archscore.metrics import card;print(card.measure(Path('.'))['details'])"`
- Fix scope: The four helpers and their call sites; rendered output unchanged.

## Re-dispatched items

| item | cell | at the baseline | after the patches | answer |
|---|---|---|---|---|
| C1 | __init__.py | literal 1 | 1 | now-as-UTC, shared with store.py; no owner module exists |
| C2 | accuracy.py | literal 2 | 2 | an array of an empty list; coincidence |
| C3 | comfort_band.py | params 0 (was 1) | 0 | gone at the baseline |
| C4 | config_flow.py | literal 33, private 0 | 7 | finding 02; the 7 are ranges of different settings |
| C5 | datetime.py | private 0 (was 1) | 0 | gone at the baseline |
| C6 | debugger.py | literal 2 | 0 | finding 02 |
| C7 | defrost.py | literal 6 | 0 | finding 02 |
| C8 | dhw_learning.py | literal 1 | 1 | today's date, shared with coordinator.py; no owner module |
| C9 | dhw_planner.py | private 1 (was 3) | 0 | finding 04 |
| C10 | dhw_schedule.py | literal 2 | 0 | finding 02 |
| C11 | inputs.py | duplication 0 (was 2) | 0 | gone at the baseline |
| C12 | name_match.py | literal 7 | 0 | finding 02 |
| C13 | narrative.py | literal 2 | 0 | finding 02 |
| C14 | services.py | literal 0 (was 18) | 0 | gone at the baseline |
| C15 | store.py | literal 1 (was 5) | 1 | see C1 |
| C16 | thermal_model.py | duplication 0 (was 5), literal 6, params 2 (was 3) | same | the cache fields and the two simulate signatures; see non-findings |
| C17 | wood_fuel.py | literal 0 (was 3) | 0 | gone at the baseline |
| C18 | unfinished list | duplication 3, layer 1, private 2, params 6, literal 97, hub and shared writes 0 | 0, 1, 0, 4, 28, 0 | each re-measured; the suite was run on both trees |
| C19 | round-12 first cut | all 160 cells |  | measured afresh here, so nothing rests on the lost report |

## Non-findings

- Counters that read 0 at the baseline: hub_solve_writes, shared_inplace_writes, untyped_payload_keys, dead_members, family_splits, import_cycle_modules, card_dead_definitions, public_unused, unread_private_globals, unused_boundary_imports, family_orphan_overrides. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py`: 0 each
- Reverting the four patches on the patched tree returns the baseline vector. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py REVERTED`: dS 0.0000 NULL
- No gate-only or scored metric rises under any arm. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py ALL A B C D`: rises=[] on all five
- setpoint_check's layer violation (0 -> 2) is no misplaced code: the module takes hass and raises issues, and carries no Home Assistant import of its own. Adding such an import for a type would read 0 and change nothing, so it is not claimed. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE layer'`: 1
- coordinator_private_reach is two reads of the public property coordinator.mode (entity.live_mode, solve_gate.async_optimize_now), counted because it passes _mode through. Moving solve_gate's test into the coordinator reads 2 -> 1 (tried, builder's run) but only relocates one condition; not claimed. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_cells.py | grep 'reach=1'`: 2
- replay_step and make_sample keep their signatures: grouping replay_step's eight inputs fails one check of tests/features_model.py that pins the positional shape (tried, 1 of 1199), and make_sample's parameters already build the typed record Sample. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE params'`: 4 left
- simulate_step and simulate_trajectory_with_dhw keep their signatures: StepInput already is the record, but by a line count over 200 test and tool lines name simulate_step, so that move needs a design; not prototyped. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py | grep 'SITE params'`: 2 of the 4 left
- Ten literal classes are not one fact: empty arrays, (inf, inf), 0..1, 10..55 and 0..30 selectors of different settings, two 0.3..3.0 domains, now-as-UTC and today's date with no owner module, thermal_model's dataclass cache fields. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_sites.py <patched tree> | grep 'SITE literal'`: 28 copies in 10 classes
- coord_footprint 2068 and coordinator_multiassigned_attrs 70 were measured and their sites listed per module; no move was prototyped, and none is claimed. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_cells.py`: 2068, 70

## Unfinished

All 160 cells are measured. The bar is not met: dS +21.8388 against 33.3321 (150% of the 30% share 22.2214). What is left would have to come from coord_footprint, coordinator_multiassigned_attrs, the card's clones and simulate_step's signature, each of which needs a design.

## Leads

- unknown: `custom_components/heatpump_optimizer/valve_store.py` `_nzone_steady`: The slab balance uses the guard ua+k_slab>0 here and in two neighbours, k_slab>0 in the conductance rule: whether the two agree for a slab zone with k_slab 0 is a question for the agreement test of step M8
- unknown: `tools/audit/archscore/vector.py` `measure`: Reads every *.py, so an AppleDouble ._*.py file in an export makes it stop with UnicodeDecodeError; this round's export carried five such files
- unknown: `custom_components/heatpump_optimizer/valve_store.py` `settled_floors`: A helper's hand-built plants raised broadcast errors in 8 cases, the same on the baseline and the patched tree; not investigated, the plants may be the fault

## Exposure

dev/governance/roles/COMMON.md, D7.md, dev/audit/README.md, tools/audit/archscore/ABOUT.md, and the re-dispatched items' own text, which names round-12 findings. No GitHub, no earlier report. Prototype code was written by helper sessions to this seat's design; every number here was taken by the seat unless marked as a builder's run.
