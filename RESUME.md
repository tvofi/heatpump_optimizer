# RESUME: r11-ci-mutation-budget, #4138 red3 (WIP; delete this file before the handoff)

The verdict being answered: verdict/4138 at 79a921ab (blocked on head 15036d67). This branch is cut from 15036d67.

## Done
- 3b54adffb2 is the failing test first. It adds a 4th check to the gate block in tests/entities.py, "every path a nightly lane's own jobs read runs that lane when it moves alone". The harness block count in dev/audit/harnesses/r11_nightly_gate_block.py changes from 3 to 4.
  At 15036d67 plus that test, the check is red: AttributeError, because there is no job_reads yet.
- This WIP commit adds tools/ci/nightly_gate.py derivation. all_paths() now unions into each lane:
  - `job_reads(lane)`: the tracked paths that the lane's nightly.yml jobs (lane_jobs: the lane's own job plus its FOLLOWERS) name, with comment lines dropped;
  - the text of each local composite action those jobs use (also uncommented);
  - an inline `sys.path` plus `import` pair, resolved to a module file;
  - `static_reads`: a measured script contributes its tests/closures.json closure. An unmeasured one is AST-followed through its imports, resolved on every directory any scanned file names, and through its path literals. A path literal is a `/` chain, or a constant passed to Path/open/joinpath; a constant passed to import_module is read as an import. A literal naming a leaf dir becomes a glob `d/*`.
- The mutant tools/ci/nightly_gate.py:87 (exact operand dropped) is targeted by the new check's 4th arm: an exact-only slow input must run slow. The kill is not yet run.

## Enumeration so far (rule: `job_reads` per lane, minus the old lane_paths exact+globs)
- slow: .github/workflows/tests.yml, tests/ha_contract.py, tests/nightly_ha.py, tests/replay_cost_draws.tsv, tools/replay/cut_day.py, tools/replay/export.py, tools/replay/synthesize.py, plus the globs tests/replay/*, tools/replay/*. tests/replay.py and tests/rolling.py were already declared.
- nightly-ha (stable) and (floor): tests/golden/config_flow.json, tests/ha_contract.py, tests/harness.py
- mutation-nightly and mutation-ledger: tests/closure.py
- Null control: before the literal rule was narrowed, the HA lanes over-read 450 files, because entities.py's closure came in through an action comment and bare-string literals matched. The current rule reads 3 for each HA lane. The check's docs-only arm (docs/README.md runs nothing) still has to be confirmed green.

## Left
1. PERFORMANCE BLOCKER: all_paths() takes 118 s wall against 9 s CPU on macOS. git ls-files takes 0.14 s, so it is not the cause. Profile it: suspect file reads across the 5 lanes, or the macOS sandbox. Then compute tracked/every_dir/by_name and parse each file only once across lanes, by caching the parse per file in static_reads. The gate job and entities.py both call it.
2. Run `python3 dev/audit/harnesses/r11_nightly_gate_block.py` (all blocks) to green. Then run the mutation proof: `mutant_run.py --probe` on a LINE_REVERT of the all_paths union line. Run the line-87 mutant by hand and expect it KILLED.
3. Decide whether to keep the declared `paths` in tools/ci/nightly_lanes.json that are now derived, and update its _comment. Update the nightly_gate.py docstring and the comments in the entities check.
4. tests/entities.py's closure now reads the action file, tools/replay/*, tests/nightly_ha.py and others. Expect prepr UNDER-SCOPED for entities.py; answer it per ci-autofix.md. Run scoped prepr (PREPR_SKIP_CLOSURES=1) and tests/structure.py.
5. Body (the new handoff-body/...-red3): `## Figures` carries the enumeration above against its dispositions, and the 9+1 mutants. Push the code to handoff/r11-ci-mutation-budget-4138-red3. Do not touch the red2 body ref.
