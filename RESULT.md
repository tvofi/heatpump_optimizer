INCOMPLETE (cut at 01:30Z, 2 January 2027; the last line says what is left)
R13-HUB-SPLIT, trial: how the builder starts, and whether the place in the plan stands. No test has run on a moved tree.
Heads: main 33fe6194ce6a; feeds 9e7bf466d976 and 9d71bb6e1d4f; lifecycle c0ea6fb6b44b; solve-inputs 390f304b2c45. The joined head is a throwaway merge of the last three; only its package files are a valid merge, its test files are not.
Scripts beside this file: moves.py (the moves, by name, to run again on a later head); edges.py (wrong-way imports by the seams of the plan); blocks.py (who edits the worker block); unbound.py (names nothing binds; 0 on the unmoved head); testbill.py (loud and quiet places in the tests).

ANSWERS, dearest first
1. The design does not fit: worker_pipe.py cannot hold the whole worker. solve_gate imports worker_pipe, log_latch imports solve_gate, and the half that waits for the answer
   needs log_latch, solve_gate, the notices and Home Assistant: a ring of imports. Smallest change: the child process and its pipe (11 names) go to worker_pipe.py, the waiting
   half (9 names) to one new module above the gate, solve_worker.py. Two readers outside the block have to be served: a coordinator method that withdraws the fallback notice,
   and a time bound that adds the reply deadline. Measured: moves.py does it on the joined head and the modules compile. Wrong when solve_gate no longer imports worker_pipe.
2. 88 places in the tests go quiet after the worker move, they do not fail. Counted on the joined head in 12 test files: 144 places fail loudly because the name is gone;
   75 assignments onto the coordinator module land on a name nobody reads any more, 6 getattr calls answer with their default, 7 patches of _await_process stay on the
   coordinator while its caller has left. worker_deadlines.py shortens the reply deadline that way three times; dst_checks.py has quiet places only. So a green suite after
   the move proves nothing until they are re-pointed. A lower bound: a name is followed inside one file only.
3. Readings go on loading the solve run if only rooms.py is cut: inputs loads 16 modules, and solve_gate, work and worker_pipe come through log_latch. Smallest change:
   WORKER_STOPPING and worker_stopping (10 lines) move from solve_gate.py to log_latch.py, which then loads const alone (8 modules before).
4. The file list is too short for every move: the plan names 5 files, the run changed 36 modules (most by one import line) and added 3. Not listed, and edited by others now:
   zone_groups.py (one-engine-end, speed, step-kernel, sysid-one-fit), mixing_valve.py (entities, write-door, hold-ledger), thermal_model.py (many), room_source.py (readings).
5. No move deletes, all carry. Lines on the joined head, before -> after: coordinator 7633 -> 7258, worker_pipe 180 -> 389, solve_worker 0 -> 207, zone_groups 679 -> 381,
   zone_spec 0 -> 307, rooms 423 -> 201, room_lift 0 -> 235, entry_config 759 -> 793, wood_fuel 681 -> 660, room_source 827 -> 822, solve_gate 556 -> 545, log_latch 127 -> 136,
   const 2138 -> 2149, mixing_valve 264 -> 254: 70 lines more in all. What the hub loses for good is 6 module globals (the plan says 7) and 11 imported names; no attribute,
   for every move takes module functions only.
6. What is left of the coordinator (lines, coordinator_multiassigned_attrs, coord_footprint): main 8210, 70, 2070; feeds 7645, 54, 1947; lifecycle 8196, 69, 2090; joined 7633,
   53, 1963. Feeds pays the attributes, this group none. All other score metrics are alike on these heads.
7. Wrong-way imports: 6 on main, feeds and the joined head, the same six. The scripts end five (entry_config to mixing_valve and zone_groups, rooms to zone_solver, thermal_model
   to room_source and wood_fuel). The sixth, thermal_model to dhw_schedule, is parsing of time windows and no yes/no question; the plan gives that row to R13-STEP-INPUT too.
   Modules loaded, before -> after: thermal_model 27 -> 14, entry_config 6 -> 4.
8. The place in the plan stands, the list of predecessors does not. Feeds and solve-inputs change nothing in the worker block, lifecycle a few lines of two functions. Missing:
   settings-table (_await_optimize and the raisers), notices and message-path (the fallback notice), seam-readings (rooms.py; it has already moved dhw_enabled_from_config and
   declared_modulation to entry_config). Start: run the scripts once those have merged, then re-point the tests, then the tables below. Only 5 text and closing groups wait.

FIRST FAILING TESTS TO WRITE
a. inputs loads none of zone_solver, solve_gate, work, worker_pipe; entry_config none of mixing_valve, emitters, zone_groups. Red today (16 and 6 modules).
b. worker_pipe imports nothing of Home Assistant; the coordinator imports neither subprocess nor pickle nor threading. The second half is red today.
c. A test may set or patch on the coordinator module only a name the coordinator itself reads; the control is one planted name. testbill.py is the start.
d. A live hub handed to await_process inside solve_worker.py is refused. Red until the tables below know the new names.
e. room_source_configured(config) equals bool(room_source.specs(config)) for every kind in both slots, an unknown kind included. Not checked yet.

TRAPS
- Checks that find the hand-off by its bare name do not see calls in the new module (from reading, not run): entities.py _P12_THREAD_ARG and _HUB_THREAD_ARGS, deployment_shape.py
  WORKER_SEAMS, features_surface.py _w4931_targets, tools/audit/enumerate.py, classes n_unbudgeted_background and n_solve_recompute. The scripts keep the old names in the coordinator.
- Tables keyed by file and function, and 39 mutation-ledger files under killed_by/coordinator.py, have to follow the moved functions.
- TARGET_COUNTS_IN is read by both halves of rooms.py and stays with the readings. payload.py needs HeldLift for typing only: imported at run time it closes a ring.
- The logger changes name with the module: whoever listens to the coordinator logger misses the fallback warning.
- Feeds and lifecycle conflict in coordinator.py in two places where each side deletes something; both resolve to nothing.

READ WHEN THIS WAS WRITTEN (the corrected scripts; the figures in 1, 5 and 7 are from the run before two corrections)
- joined head: coordinator 7633 -> 7258 lines; modules with an unbound name: 0; wrong-way imports: 2
- main 33fe6194ce6a: coordinator 8210 -> 7837 lines; modules with an unbound name: 0; wrong-way imports: 2
- feeds 12ca8d02717c: coordinator 7645 -> 7271 lines; modules with an unbound name: 0; wrong-way imports: 2
- lifecycle 02794f2b06eb: coordinator 8198 -> 7825 lines; modules with an unbound name: 0; wrong-way imports: 2
- solve-inputs d5b45ea6c648: coordinator 8209 -> 7836 lines; modules with an unbound name: 0; wrong-way imports: 2
- against main, newest heads: 12ca8d02717c worker-block changed: -; 02794f2b06eb worker-block changed: ['_shutdown_process_pool', '_run_in_process']; d5b45ea6c648 worker-block changed: -
- the whole run on the joined head: 36 modules changed, 3 new (room_lift.py, solve_worker.py, zone_spec.py), +1094 -1019 lines
- modules loaded after the moves: entry_config: 4 const drift plan_step zone_spec; rooms: 12 batchmath comfort_floor const drift emitters mixing_valve payload room_lift rooms zone_groups zone_solver zone_spec; inputs: 15 batchmath comfort_floor const drift emitters entry_config log_latch mixing_valve payload plan_step room_lift rooms zone_groups zone_solver zone_spec; thermal_model: 14 const cop_law dhw_schedule drift emitters entry_config flow_lift mixing_valve plan_step presets valve_store zone_groups zone_physics zone_spec; log_latch: 1 const
- wrong-way imports left: settings  -> solve run  payload.py:43 top from room_lift import room_lift; physics   -> hot water  thermal_model.py:136 top from dhw_schedule import DHWWindowError, FULL_DAY, Window, ov
- architecture score, joined head, before -> after: import_cycle_modules 0 -> 5
- score.py: "admissible": false,
- score.py: "dS": -2.585,
- testbill.py at main 33fe6194ce6a: TOTAL {'QUIET assignment': 72, 'loud read': 132, 'still there, read': 21, 'still there, import': 1, 'loud import': 4, 'QUIET getattr default': 6, 'QUIET patch: caller moved': 7, 'loud patch': 2} in 12 files
Left: a script that re-points the tests (testbill.py only lists the places); then tests/worker_deadlines.py on the moved and on the unmoved head; the budgets of tests/structure.py on the moved tree; the score of each move on its own; test e.
