Fix done: 9ab077303b3c4a4d65b30f790e700b61d1b0b491

Ready for the fix review of #5070 (group R13-HOTFIX-LIVE-1). Code: `handoff-wip/r13-hotfix-buffer-rate`; base main 2c64fe34c45. Main has moved to d555c0ea75b since; the merge is clean (only `tests/structure_budgets.json` overlaps, and its merge driver asks for `structure.py` to be run again after it).

**One point for the owner before the release.** Nothing in the store tells a rate the owner set by hand from the old 6.0 default when neither has a sample. Since v6.7.10 `set_thermal_parameters` also writes the rate to the entry's options, and such a rate is kept. A rate set that way on v2.6.0 to v6.7.9, never set again and never followed by a sample, goes to the tank's default and has to be set once more. Three checks from #4997 kept such a rate; #5070 asks for the opposite, so they now set it in the options. This belongs in the release note.

## What changed

- One rule, `_gives_way`, for the buffer rate, the COP scale and the solar aperture: an edited setting or a count of 0, and the stored ratio yields. No threshold, no case for a value at a bound.
- The default comes from the configuration, not from the live parameters, which carry the learned rate. Before, a volume edit and a snapshot restore restarted from the learned value.
- `_async_learn_emitters` (#5067) is not touched.

## The brief's questions

- COP scale: changes only at 0 samples, where the stored value is the configured scale or a probe's dither step, never a measurement. Unchanged under a COP map.
- Solar aperture: a learned scale always has a count, so none is lost.
- A store without `buffer_cooling_samples`: no release tag wrote one (every tag that saves the rate saves the count). The rate is kept at that load. The next save records a count of 0, as before, so a later start gives it the default.

## Evidence

- Before the repair both stores of the issue end at 8 times the default, through `async_load`; after it at the default, also at the second start.
- Learned rates with 1, 10 and 400 samples survive, with and without the anchor: no valve, throttling valve, two stores, combi. No buffer: no standing loss either way. Changed volume: starts again.
- Mutation: 8 new sites pinned, 0 left; `--max 0` accepts. One PROOF line and ten hand mutants, all killed.
- Golden drift: none in 57 scenarios, no claim. `structure.py` passes, no budget raised. Architecture score dS +0.0000.
- Scoped gate: 33 of 34 scripts pass at 2687ea4cd61; the commits after it change only mutation pins.

## Not verified

- `tests/typing_ruler.py` is red in this box: 29 mypy errors, the same counts on main, none in a file of this diff. The type census is left to CI.
- The gate's scripts were run one by one, not through `run.sh`.
- The issue's plan figures were not measured again. No real installation was used.
- `prepr.sh` passes with its code and closure steps skipped as ruled; the red history was not read here.
- #5070 still owes the Root cause section of a released defect; that is a separate seat's.
