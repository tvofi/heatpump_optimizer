# verify-D7-1: nine findings of D7, audit round 13

All nine concern `tests/structure.py`, a development gate. None changes what a house does. The harnesses ran on a four-core cloud box: load1 1.4-3.5, thread_factor 1.000 (1.108 for v_seam.py, which runs four worker processes); counts, not timings.

| finding | vote | severity | reproduced | my own number |
|---|---|---|---|---|
| D7-s1-01 | verify | low | 8 observed pairs, 5 unlisted, row 9; perturbed 6 | 7 distinct members read, 3 by direct spelling, 4 only through a dotted string; 10 reads, 9 with one learner removed. The finder's 5 counts _learned twice, once per reading function |
| D7-s1-02 | verify | low | 33 rows, 24 on Protocols; declare 34/25; strip 7/0 | 24 of 33, all 24 with a typed load, 4 Protocol classes |
| D7-s1-03 | verify | low | 10 fields + 9 attributes = 19; 3 counted by a ratchet row; 0 rows moved by ten more | 19 (17 by bytecode alone, 2 keyword names resolved); 3 named nowhere outside their definition |
| D7-s1-04 | verify | low | 37 sites in 10 modules; ratchet 0; one more 38 against 0 | 38 sites (42 raw less 4 NamedTuple API sites) |
| D7-s1-71 | weaken | low | 9 -> 16 (delta 7) | 16 weighted (10 reads + 2 writes x 3); 7 reads unlisted |
| D7-s1-72 | weaken | low | misbound 1 -> 0 (['path'] -> ['coord']) | 1 misbound unit of 25 live calls; 0 live rows moved; probe 0 against a true write, 3 when fixed |
| D7-s1-73 | weaken | low | 306 -> 411; 8 descriptors; 4 seams; 11 methods | 306 -> 411 (edges 196 -> 219); 12 non-core methods in 4 seams read a _pipeline view |
| D7-s1-74 | weaken | low | 4 -> 5; debugger.py 7 -> 321 | 0 of 315 names bind debugger.py; the latent gap takes coordinator.py from 76 to 0 |
| D7-s1-75 | verify | low | 70 -> 74 (75 with mutators) | 67 -> 70 in the class's own methods (+3; the fourth lies outside it) |

Arch-score rows were measured on a copy of the tree without the sidecar files; there `private_cross_module` reads 2 against a budget of 17.

The five twin harnesses fail as shipped in this export, because it holds five `._*.py` sidecar files. `tests/structure.py` has no filter for them either, so the gate was run on a copy without them.

## D7-s1-01: verify, low

- Metric: Private members CoordinatorDiagnostics.of fetches from a recording stand-in, by whether any direct spelling (coord._x, getattr(coord, '_x')) names them
- Method: V1 reach_runtime.py with and without --perturb; V2 $HOME/verify-D7-1/v_reach.py (recording object, independent of structure.py); gate run $HOME/verify-D7-1/v_mutants.py s1-01
- Reproduced: 8 observed pairs, 5 unlisted, row 9; perturbed 6
- Independent: 7 distinct members read, 3 by direct spelling, 4 only through a dotted string; 10 reads, 9 with one learner removed. The finder's 5 counts _learned twice, once per reading function
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The reads themselves run in real Home Assistant on every diagnostics download.
- Class: N-structure-blind
- Seam rule enumerates: yes for the classes beside the coordinator; as a run-time rule it is a lower bound
- Attacks:
  - Perturbation moves as stated: 9 -> 6.
  - Null: 0 private reads seen from other modules, and the ratchet's private row is 0.
  - Real gate: the respelling makes tests/structure.py exit 2, 'BUDGET IMPROVED', and ask to record the lower row. No reach was removed, so it rewards the respelling.
  - Arch-score vector: no row moves, so no other instrument covers it.
  - House: nothing wrong, ever. Developer: an understated row about one read-only diagnostics view; low is right.
  - Same fault as D7-s1-71, counted as pairs rather than weighted reads.

## D7-s1-02: verify, low

- Metric: name_kept_members rows whose class typing.is_protocol confirms and whose name is loaded off a parameter annotated with that Protocol
- Method: V1 protocol_rows.py, all arms; V2 $HOME/verify-D7-1/v_protocol.py (imported classes, annotations); gate run $HOME/verify-D7-1/v_mutants.py s1-02
- Reproduced: 33 rows, 24 on Protocols; declare 34/25; strip 7/0
- Independent: 24 of 33, all 24 with a typed load, 4 Protocol classes
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. Any edit to a package Protocol meets it.
- Class: N-structure-blind (nearest; here the metric over-counts rather than misses)
- Seam rule enumerates: yes: it finds every Protocol class and its rows
- Attacks:
  - Perturbation moves as stated: 33/24 -> 34/25. Null (bodies stripped): 7/0.
  - All 24 rows have a load through a receiver typed as that Protocol, so 'type the receiver' is already done for every one.
  - Leave-one-out: _Horizon carries 16, Named 6, _BoostCoord 1, _ShowFormParent 1. Without _Horizon 8 of 17 remain, so it is not one class's artefact.
  - Real gate: declaring one member on _Horizon is refused (name_kept_members 34 > 33), a false refusal; the two added lines also trip module_excess_loc.
  - The rule's text does not mention Protocols.
  - House: nothing wrong, ever. Developer: a refusal with no honest remedy but a budget raise; low.

## D7-s1-03: verify, low

- Metric: Of the 19 named members, those with no attribute load in the package's compiled bytecode and no string that could read them
- Method: V1 unread.py --perturb --ratchet and read_sentinel.py; V2 $HOME/verify-D7-1/v_unread.py (bytecode) with $HOME/verify-D7-1/kw_check.py; gate run $HOME/verify-D7-1/v_mutants.py s1-03
- Reproduced: 10 fields + 9 attributes = 19; 3 counted by a ratchet row; 0 rows moved by ten more
- Independent: 19 (17 by bytecode alone, 2 keyword names resolved); 3 named nowhere outside their definition
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The members exist in production objects.
- Class: N-structure-blind
- Seam rule enumerates: mostly: 16 NamedTuple fields are listed but not counted
- Attacks:
  - Perturbation moves as stated: 10 -> 9 fields. Ten more unread fields move 0 dead rows.
  - Sentinel null: 0 reads over six cycles, 7 of 8 owners driven; DhwPlan was not driven, so that member rests on the static count.
  - Bytecode leaves 17 plainly unread; the other 2 appear only as keyword names of the OptimizationResult(...) call, which are stores. So 19.
  - 16 of the 19 names also occur in tests or tools (a name match, so some are other objects'). Only space_drivers, store_flux and _last_separable occur nowhere else. Most of the list is test-observed state, not plain dead weight; _ThreadHandle.library is a deliberate keep-alive, as the finder says.
  - Real gate: two unread fields added to OptimizationResult pass (exit 0) and no arch-score row moves.
  - House: nothing wrong, ever. Developer: a dead field can be added unnoticed; low.

## D7-s1-04: verify, low

- Metric: Loads x._m where _m is a private method, property or class-level callable that a runtime walk finds only on classes of other modules, x not self/cls/super, never stored, NamedTuple's public _asdict/_replace left out
- Method: V1 foreign_private.py; V2 $HOME/verify-D7-1/v_foreign.py (imported classes); gate and arch-score runs $HOME/verify-D7-1/v_mutants.py and v_arch.py s1-04
- Reproduced: 37 sites in 10 modules; ratchet 0; one more 38 against 0
- Independent: 38 sites (42 raw less 4 NamedTuple API sites)
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The 37 sites are production code.
- Class: N-structure-blind
- Seam rule enumerates: nearly: misses private callables bound by assignment (1 site) and leaves out stored names such as flow._data and flow._entry
- Attacks:
  - Perturbation moves as stated: 37 -> 38 while the ratchet row stays 0.
  - Strongest attack: the other ratchet has a row private_cross_module. It counts module-level private names (m._x); planting planner._dhw_shortfall in whatif.py moves no arch-score row, and tests/structure.py exits 0. The gap stands in both gates.
  - My count is 42 raw less 4 NamedTuple _asdict/_replace sites = 38. The extra site is zone_flow.py:253 _zone_rooms_widget, bound by assignment rather than def.
  - Leave-one-owner-out on the raw 42: without DhwPlanner 23, without the options flow 30.
  - None of the sites is the coordinator's.
  - House: nothing wrong, ever. Developer: coupling left by a class split is not priced; low.

## D7-s1-71: weaken, low

- Metric: Private reads CoordinatorDiagnostics.of makes of a recording stand-in, less those spelt directly
- Method: V1 h_onespelling_indirection.py; V2 $HOME/verify-D7-1/v_reach.py
- Reproduced: 9 -> 16 (delta 7)
- Independent: 16 weighted (10 reads + 2 writes x 3); 7 reads unlisted
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The reads run on every diagnostics download.
- Class: N-structure-blind
- Seam rule enumerates: no: the rg pattern finds the table, the wrapper and _view's own definition, but not the three cls._read(coord, '...') call sites
- Attacks:
  - Perturbation moves as stated: 9 -> 16. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py, which leaves those five out. An export artefact, not a fault of the finding.
  - My count: 10 reads, 3 spelt directly, 7 missed; 10 plus two context writes at weight 3 = 16, the finder's figure.
  - Null: an already inline literal is handled (loop_setattr_writers=2).
  - Severity: medium needs a defect with a workaround or a bounded cost; this is one row 7 too low about a read-only view, and no reach outside coordinator.py is hidden today.
  - House: nothing wrong, ever. Developer: the row understates; weakened to low, hygiene.
  - Same fault as D7-s1-01.

## D7-s1-72: weaken, low

- Metric: Live static units whose inferred coordinator parameters change when a self./cls. call of a @staticmethod binds 0 parameters, and the ratchet rows that change with them
- Method: V1 h_static_callee_skip.py; V2 $HOME/verify-D7-1/v_static.py (probe checked against Python's executed binding); gate runs $HOME/verify-D7-1/v_mutants.py s1-72 and s1-72-control
- Reproduced: misbound 1 -> 0 (['path'] -> ['coord'])
- Independent: 1 misbound unit of 25 live calls; 0 live rows moved; probe 0 against a true write, 3 when fixed
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The misbound call is live production code; a hidden write is not present today.
- Class: N-structure-blind
- Seam rule enumerates: no: the command checks only _read and a synthetic case, not the 25 live static calls
- Attacks:
  - Perturbation moves as stated: 1 -> 0; synthetic 0/3 -> 3/0. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py, which leaves those five out. An export artefact, not a fault of the finding.
  - 25 live self./cls. calls of static methods exist; 1 unit is misbound (_read), and the fix moves 0 of 5 live rows. Today's numbers are right despite the fault.
  - Null: the same probe as an ordinary method is charged 3.
  - Production mutation in coordinator.py: 'coord._zz_planted = 1' inside the static _read passes the real gate (exit 0). The same write in the classmethod 'of' is refused (coordinator_attrs 102 > 101, coordinator_module_reach 12 > 9). So the hole is real.
  - Arch-score: only coord_footprint moves by 1, far under its budget.
  - House: nothing wrong, ever. Developer: a latent hole that misstates no row today; weakened to low.

## D7-s1-73: weaken, low

- Metric: seam_cut_total by the unmodified seam_metrics with the dotted views respelt as property(lambda s: s.a.b), a spelling the rule already reads, less the same with nothing respelt
- Method: V1 h_dotted_view_seam.py; V2 $HOME/verify-D7-1/v_seam.py (source respelt, instrument untouched); gate run $HOME/verify-D7-1/v_mutants.py s1-73
- Reproduced: 306 -> 411; 8 descriptors; 4 seams; 11 methods
- Independent: 306 -> 411 (edges 196 -> 219); 12 non-core methods in 4 seams read a _pipeline view
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The views are live production code.
- Class: N-structure-blind
- Seam rule enumerates: yes: all 8 dotted views
- Attacks:
  - Perturbation moves as stated: 306 -> 411, cross edges 196 -> 219. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py, which leaves those five out. An export artefact, not a fault of the finding.
  - Same 411 and 219 without patching the instrument, so the figure is not an artefact of the finder's patch. Null: respelling the undotted views changes nothing (306).
  - Leave-one-out: dropping _pipeline.hub.result gives 365; respelling only it gives 417, more than all together. The size rests on one view and is not additive, so 411 is not a sound price. The edges (+23) and the 4 seams are the firm part.
  - 'Unpriced' is too strong: each view is still charged as a plain attribute under its own name; what is missed is that five names are one _pipeline.
  - Real gate: the behaviour-neutral respelling is refused (411 > 306), so the row depends on spelling.
  - House: nothing wrong, ever. Developer: a neutral edit can be refused, and a dotted view reads cheaper; weakened to low.

## D7-s1-74: weaken, low

- Metric: Names of const.py that a module's code spells, tested by renaming one CONF_* symbol and comparing what conf_keys returns
- Method: V1 h_const_dynamic_reads.py; V2 $HOME/verify-D7-1/v_const.py
- Reproduced: 4 -> 5; debugger.py 7 -> 321
- Independent: 0 of 315 names bind debugger.py; the latent gap takes coordinator.py from 76 to 0
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The enumeration runs in real Home Assistant when a debug bundle is built; the spelling the row misses by name has no live site.
- Class: N-structure-blind
- Seam rule enumerates: yes: 8 dynamic calls on 6 lines
- Attacks:
  - Perturbation moves as stated: 4 -> 5. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py, which leaves those five out. An export artefact, not a fault of the finding.
  - The headline count does not hold: debugger.py spells 1 CONF_* name and replay_doc.py none; renaming a CONF_* symbol changes conf_keys' result by 0. It enumerates a namespace and depends on no single name, so 7 is a fair reading of 'distinct names read' and 321 is not.
  - conf_keys returns 314 keys from 315 names.
  - What does hold: coordinator.py's 76 names respelt getattr(const, 'X') read 0, while const.X reads 76. But no live site uses a literal name there (0 of 8 dynamic sites), and thermal_model.py is over 50 already.
  - House: nothing wrong, ever. Developer: a latent way round the row, unused today; weakened to low.

## D7-s1-75: verify, low

- Metric: Coordinator attributes with two or more methods of the class that rebind them, then also counting self.X[k] = and self.X.y = as writes
- Method: V1 h_multiassigned_mutators.py; V2 $HOME/verify-D7-1/v_writers.py (class's own methods only); gate run $HOME/verify-D7-1/v_mutants.py s1-75
- Reproduced: 70 -> 74 (75 with mutators)
- Independent: 67 -> 70 in the class's own methods (+3; the fourth lies outside it)
- Reach: The flaw is in tests/structure.py, a development gate that never runs in Home Assistant; no stub symbol is involved. The writes are live production code.
- Class: N-structure-blind
- Seam rule enumerates: yes for the coordinator's holders: it applies _reach_sites' own rule to every unit
- Attacks:
  - Perturbation moves as stated: 70 -> 74, 75 with mutator methods. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py, which leaves those five out. An export artefact, not a fault of the finding.
  - Inside the class alone: 67 -> 68 with subscript stores (_energy_totals) -> 70 with component fields (_external_heat, _sysid). The finder's fourth, _thermal_model, is written at coordinator.py:1987, outside the class.
  - Attack on intent: the row's text says 'stored by more than one function', which fits rebinding, and three of the four are fields of a component object, not coordinator state. Only _energy_totals is plainly the coordinator's own. So the remedy may be a documented rule instead of a new count.
  - Real gate: a second function writing _input_returns in place passes (exit 0); in arch-score only coord_footprint moves by 1, under budget.
  - House: nothing wrong, ever. Developer: two rules for one word; low is right.
