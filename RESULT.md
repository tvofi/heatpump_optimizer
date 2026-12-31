Fix done: fcd04fa7899e037e1bb7dd342ad683d4f01091ff

On refs/heads/handoff-wip/r13-plant-build-speed, on top of d80588f0e958218565f31c69e6af301c52c4386d. No pull request. Not joined with main here; `git merge-tree` with it reports no conflict.

## Answer to the decision
**Not safely under 240 s on the slowest runner.** One slab fit runs 0.917 times the base's instructions. The step-speed fix scaled the runner's 342 s to 253 to 262 s; times 0.917 that is 232 to 240 s, at the limit with no margin. That is an estimate: nothing was run on a GitHub runner. A slower day than 342 s goes red again. What is left is the steps themselves and their number in the fit.

## The fix
- `_own_copy` in zone_physics.py: one pass over the values. What can be edited in place is copied and watched, the rest is shared, and a scalar is not asked for a hash. No list of names and no kind of house: a field added later is covered by its value.
- Sharing one plant between models was looked at and left: 5,293 of 5,890 builds had parameters seen nowhere before, so at most 10 % could be saved, for a second cache.
- Limit, the same as at the base: an object that has a hash and can still be edited inside counts as fixed. No parameter field holds one today.

## Time
| | base | fix |
|---|---|---|
| one build, us, medians over two rounds (this box) | 189 | 129 |
| instructions of one slab fit, callgrind, start-up taken off | 8.464 bn | 7.765 bn (0.917) |
| short fits in turn on one core, median of paired ratios, three cores, 48 pairs each | 1 | 0.947, 0.857, 0.912 |
| frontier script, CPU s, five runs each, alternating, two cores | 125.7 128.3 145.1 156.0 164.1 | 120.4 136.4 141.7 148.5 151.9 |

The full runs swing by 30 % within one tree here, so their medians (145.1 and 141.7) do not settle a difference this small. The instruction count carries the claim. It is one fit, typical_slab at sigma 0.02. All ten full runs printed the same RESULT lines.

## Never stale, and the same numbers
- ident.py: 600 random houses of one to three zones, every store setup in it: output byte-identical to the base.
- stale.py: 12,921 comparisons, 16 stale, all writes that go past `__setattr__`; the reviewer's own run of the step-speed fix had the same 16.
- crash.py: 0 exceptions and 0 stale at rest in 2.6 million steps.
- **thread.py tests nothing here**: it places its edit through the deep copy of the whole parameters, which is gone, and prints "edited False" on every row. harness/lines.py replaces it: a field assigned at each executed line of the build, 2,508 edits, 0 stale; with the stamp taken after the copy, 1,201 stale.
- The race pin in guard_pins.py had gone empty for the same reason. It now places its edit in the scan and asserts that it landed. Two pins are new: a new editable field is copied and watched; caches are not watched.

## Checks
| check | result |
|---|---|
| guard_pins | pass |
| features_model | pass |
| golden, drift mode against the fork point with main, 6d1eb7ec38 | no unclaimed drift, 57. The stored fixtures differ in value from what this box computes, at the fork point alike: its build |
| structure | pass, no raise; also joined with main |
| mutation_table | --pin-killed: 2 sites, both killed; --scope changed --max 0: pass (empty pool). One ledger row deleted: its line is gone |
| hand mutants of the copy | 5 of 5 killed; skipping the scalar test is equal in result, only slower |
| scoped gate, tests/run.sh, GATE_SCOPE=auto | pass, rc 0: 42 scripts passed, 4 scoped out (frontend, ha_contract, md_tables, open_meteo); stress and harness_headers included, the frontier script at 145.4 CPU s there |
| prepr.sh, scoped | one refusal, below |

**prepr refuses check scopes**: D5 s10 holds 4982 units, D5 s4 4588, D6 s10 4590 (max 4500). The base alone is refused in the same three (4981, 4588, 4590); this change adds one unit to D5 s10. The brief allows a scope edit for D5 s2 only, which is not refused, so scopes.json was not touched.

Golden without a reference compares with today's main and refuses on the card claim file, since main has moved past this base; so it was run against the fork point.

The red history was not read here. tests/features.py was not edited.
