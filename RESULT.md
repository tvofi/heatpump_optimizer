Fix done: d80588f0e958218565f31c69e6af301c52c4386d

On refs/heads/handoff-wip/r13-step-speed. No pull request. Base: main 3e0d92eee2 merged with 6d1eb7ec38. Main is now 718a1296a7; this head was not joined with it here.

## The fix
- A prepared plant is found by a stamp on the parameters, not by comparing every field. An assigned field renews the stamp; lists and tables edited in place are watched on their own; the whole `==` runs only after a write or a replacement. One mechanism for every house.
- A lone step copies the state by its `__dict__`, not through `copy.copy`.

## Review 8f3e52c43f, both blocking findings
- The stamp is taken before the deep copy.
- An assignment renews the stamp instead of removing it, and only where one exists. The remedy as written put a token in `__dict__` at construction, which broke a guard pin that rebuilds parameters from `__dict__`.
- One guard pin for each, red without its line. The reviewer's thread.py finds 0 stale houses at this code. Their crash.py raised nothing, but reached only 1,836 steps here, so it shows little.
- The stray blank line in tests/features_model.py is gone.

## What each new part cost (us, timeit on this box, base)
whole-parameter `==` 4.3 (finding the plant was 4.5, now 0.2); `copy.copy(state)` 1.24 against 0.45; the step's einsum 1.8 (kept: it is what keeps a lone step bit-equal to a batch); tank cooling 0.3. Not every part of the step was priced.

## `_compute_baseline_power`
Not changed. It is a feedback loop, each step's power depending on the state before, so batching it is not simple. It gains from the faster step only.

## Figures
| | dfbf802919 | base | fix |
|---|---|---|---|
| us a step, medians of 5 alternating, first head | 7.15 | 14.05 | 8.83 |
| us a step, 10 rounds pinned to a core, this head | 6.05 | 15.22 | 9.39 |
| sysid_estimator_frontier.py CPU s, medians of 5, first head | 160.0 | 185.1 | 136.7 |
| replay synthetic-dhw-only CPU s, 5 alternating, first head | - | 12.2 | 12.3 |
| replay cpu_ratio, median of 12 alternating, first head | - | 3.01 | 3.08 |

The goal of 9 us is not steadily met on this box: one tree swings from 8.0 to 10.3 us between runs. The pinned run had the first head at 8.91 and this head at 9.39, ranges overlapping; the remedy adds no work to a step. The reviewer measured 8.3. Replay shows no gain and no loss beyond its spread.

## Where the frontier script's time goes (cProfile, first head, 360 s under the profiler)
- 7.2 million simulate_step calls, 277 s cumulative (77 %). The largest own times: `_step_unvalved_1z` 43 s, `step_nodes` with einsum 38 s cumulative.
- About 118,000 plant builds, 87 s cumulative (24 %): the fit makes new parameters for each path, and each path deep-copies them and rebuilds. dfbf802919 had no plant to build.
- Part of that build cost is new with this fix: the scan for editable fields, 49 us of a 136 us build (90 us at base), about 5 s of the script's 137 s.
- Toward the slow runner: at a ratio of 0.74 to 0.77, its 342 s still ends near 253 to 262 s, over 240. What would be needed, estimated and not measured: copy only the editable fields instead of the deep copy (up to 37 us a build), and skip scalar types in the scan (measured, 27 us a build). Together about 10 % of the script, about 230 s. The rest is the step itself, or fewer steps in the fit.

## Checks
| check | result | tree |
|---|---|---|
| guard_pins | 1204 pass | this head |
| features_model | pass | this head |
| golden.py, drift mode | no unclaimed drift, 57 | this head |
| bit identity, 200 random houses (1 to 3 zones, 8 store setups) and 55 stress scenarios, base against fix | every result field equal as raw bits except solve_time_ms (wall clock); a 1e-9 change of the loss scale changed 24 of 24 houses | this head |
| structure | pass, no raise; class_excess_loc and module_excess_loc each down 1, recorded | this head |
| mutation_table --scope changed --max 0 | pass; sites killed by tests/guard_pins.py | this head |
| scoped gate, tests/run.sh, GATE_SCOPE=auto, 41 scripts | 40 pass, stress and harness_headers included; golden.py failed (below) | 4d2b45880f, not re-run |

golden.py in the gate ran in strict mode. 56 of 57 scenarios differ in strict mode on the base too, and its output on the base and on 4d2b45880f is byte-identical: this box's build, not the fix.

No prepr.sh run (no pull request). The red history was not read here. tests/features.py was not edited.
