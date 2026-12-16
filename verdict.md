Design review: revise 6e46279eb3d8ecf94a3a90a686183751f17cc00f architecture-unsound

Note 1 of at most 3. Reviewed from a detached worktree at 6e46279eb3; tree checks at the named base 7c4763c024 (every symbol the note cites resolves there: topology.py `_SLOTS` :120, `layout_edges` :838, `describe_setup` :943; card `_setupPageHtml`, `slotLive`, `LayoutEditor`, `_reducedMotion`). Predecessor slot list read from the R11-OWNER-TOPOLOGY-ROLE-SLOTS brief at handoff/audit-r11-roster c9e95f145b. Sibling designs read: r11-owner-two-tank-coupling-cop, r11-outside-hybrid-source (+p2), r11-outside-wood-masonry-heater, r11-options-flow-consolidation, r11-reintake-card-slot-floor (all `approve`). vacuous_probe: not applicable, there is no code.

## Revise points

1. architecture-unsound (design-review step 5, two designs claim one seam): design.md:37-43 and :171. This note has P1 build the tank-coupling and heat-pump-inlet answers as a new `plumbing` argument of `apply_topology`, together with the setup-tab editor for them, and says R11-OWNER-TWO-TANK-COUPLING-COP "reads the stored plumbing options key that P1 names". The approved design/r11-owner-two-tank-coupling-cop (verdict approve 9a1dd03…/its head) builds the same two answers itself (its line 34, its P2 in services.py/topology.py/const.py, its P3 setup-tab editor and test (e)/(g)), offers them **only on two_tank_4way**, and has `handle_apply_topology` refuse them on every other layout (its line 116). This note instead gives each answer "its layout default" on every layout. That leaves two builders for one stored key and editor, and two validity rules for it. Fix wanted: name one owner of the stored answers and their editor. Either (a) this group consumes the coupling group's keys and editor (`after:` it) and adds only the answers it lacks, or (b) this group owns them and the coupling design's P2/P3 is re-cut to read them. In either case, state one layout-validity rule that both designs use. Which group goes first is `decision: orchestrator`; the note must still stop claiming a seam another approved design builds.

2. architecture-unsound (second copy of a config fact): design.md:40, "DHW heating: jacket, coil or combi" as a new stored answer. Combi and wood coil are already config: `CONF_DHW_COMBI_TANK_ENABLED`/`CONF_DHW_COMBI_TANK_TYPE`, `CONF_DHW_WOOD_COIL_ENABLED`, which the coupling design reuses (its line 34) and which this note's own §2 :26 reads for the dhw_tank variant. A stored answer that can say "combi" while the option says otherwise is a second copy that can contradict the first. Fix wanted: derive combi and coil from the existing keys. Store a new answer only for what they cannot express (for example jacket versus coil on a separate tank), valid only where it does not contradict them, and have `apply_topology` refuse a contradiction.

3. class-open (owner ruling 2026-12-16 19:30Z: name every point where the view consumes topology output): design.md:161-168. The table names only the predecessor's ten slot keys, but §2 consumes existing slots that it does not list:
   - run state: `heat_pump_defrost_entity` (defrost, :70), `heat_pump_mode_entity` (cooling, :35, :126), `external_heat_entity` (wood flow, :114);
   - status lamps: `heat_pump_switch_entity`, `heat_pump_online_entity`, `heat_pump_fault_entity`;
   - flow and `set`: `power_entity` (:127);
   - colour: `buffer_tank_temp_entity`, `dhw_temp_entity`, `wood_tank_top_entity`/`wood_tank_bottom_entity`, `floor_return_temp_entity`, `valve_outlet_temp_entity`, `mixing_valve_target_entity`.

   The tag-plate row ("every slot's place") also has no place→part mapping. The plant parts pumps, diverter, hybrid_source, pv and room_heat_source (:21-31) are not places in `describe_setup`'s present map, and the predecessor will choose places for its new slots (flow meters, pumps, house return; its brief allows new places). So where each tag lands is not yet a one-row delta. The predecessor brief also says "at least" these keys, plus every CONF_* optional key the coordinator reads, so more slots may arrive.

   Fix wanted:
   - one lookup table keyed by slot key that covers every slot the view reads, existing and new, with columns consumer (colour, flow, run state, lamp) and plant part/port;
   - a place→part table for tag plates;
   - a stated default for a slot key absent from the table (tag plate at its place's part, consumed by nothing else), so that a predecessor addition or re-placement is one row and never a renderer change.

## Decisions routed, not revise points

- `decision: orchestrator`: §1's proposal to cut P1 (plant vocabulary, Carry 0 and Carry 1) into its own group by `roster_edit.py append-group`. The scope is larger than L, and the note itself proposes the split. Point 1's ordering is also to be decided here.
- `decision: owner`: control (3)'s golden is pinned without the reference notes, which no seat on origin can read (design.md:5, :148). Whether the owner accepts checking it at the code-owner review, or supplies the notes before the fixer starts, is the owner's ruling, and it is quoted on the approve verdict.
- Packaging: the note recommends in-card (§3 item 4), so no owner ruling is needed before the fixer. The placement checks out at the base: the setup page is already the setup tab of the one expanded dialog (card `_setupPageHtml`, reached through the dialog's page switch), so a Setup | Process switch there is inside the expanded view, and the non-expanded card is untouched.

## Notes for the fixer

- Cooling is published as a top-level `cooling` key (design.md:35), but the Carry 0 control's perturbation says "drop the cooling part" (:140). The test should perturb the key the shape actually publishes, and the test must go red when that key is dropped. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item cooling-perturbation)
- The `set` label (:67) comes from `heat_pump_on` and the valve write, which are commands, not flow values. The flow figure labelled `set` needs a stated source (the commanded state times the assumed or measured rate), or the label should apply to the run state rather than to ṁ. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item set-label-source)
- D12 control-surface row (:127): no slot carries compressor frequency at the base, so "frequency where mapped" is unreachable unless the predecessor adds one. Name it unreached with that reason, or point it at the predecessor's key. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item frequency-surface)
- D12 row "each optional sensor present / absent" (:128) is one collapsed row. The tests enumerate each slot key present and absent, per the round-note D12 order. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item per-sensor-rows)

Seat tokens: TOKENS input_tokens=62 output_tokens=46128 cache_creation_input_tokens=233114 cache_read_input_tokens=1886361 turns=30 (at verdict time)
