STATUS: FINAL

# R12 pre-intake — D1 verifier, lens 2 of 3 (V2 independent)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees, one per sub-seat (7 opus sub-seats).
Input: `r12pre/find/D1-k1` (3), `-k2` (16), `-k3` (13) — 32 findings, all examined.

Per finding: finder harness re-run, its perturbation re-run, its null control re-run (readings quoted in
`verdicts.jsonl`), plus an independent harness (`v2/<id>.py`, run from a baseline worktree root with
`PYTHONPATH=tests/hastub`) driving the production symbol under the sub-seat's own metric definition.

## Tally
- confirm: 31
- refute: 1 (D1-k3-8) — goes to the judge
- void: 0 (every finder harness moved under its own perturbation; every null control held)
- security/privacy dropped: 0

## Refute
- **D1-k3-8** (forecast row guard after unit conversion): asymmetry reproduces in the stub (m/s keeps 48 rows;
  km/h and imperial raise), but real Home Assistant 2026.12 (`/opt/hpo/venv-ha`) raises inside
  `WeatherEntity._convert_forecast` on every non-dict row before `weather.get_forecasts` returns (3 of 3 bad rows),
  so no unit path reaches the integration with such a row in real HA. At most defensive hygiene.

## Severity notes (confirm, with suggested weakening or scope note)
- D1-k1-1: high kept on consequence (switch left off; permanent on disable); window is the store-save latency — 7/12 unload start times inside a 10 ms save, 0/12 outside, 0/12 fixed.
- D1-k1-2: medium; ~0.4–2 MB retained per reload (tracemalloc, provisional); 4/4 coordinators survive gc.
- D1-k1-3: medium; reproduces on a serial executor (no concurrency needed): humidity change between two asks → 22.99 vs fresh -0.0. Only humidity tested of the listed live reads.
- D1-k2-2: suggest medium (bounded by clock error; every re-arm logs WARNING). 50/61 hourly restarts re-arm with a 48 h-ahead writer vs 2/61 honest.
- D1-k2-3: medium, arguably low (feeds diagnostics and one sensor). First new row at reader hour 49 vs 1.
- D1-k2-4: wording — 4 of 5 planted rewrites do leave one DEBUG line; "zero records at any level" holds only when the rewritten value lands inside its declaration. Undecodable JSON is logged at ERROR by real HA's Store.
- D1-k2-5: suggest medium or low — no flow writes a list/dict choice (hand-edited entry only); defect lies in `entry_config._one_of` itself (raises at the current version too).
- D1-k2-7: slightly wider than claimed — v2 records drop silently too.
- D1-k2-8: high per rubric, medium arguable (bounded to intervals captured while the fee sensor is unreadable). `tests/features.py:64432` pins only the reader's None.
- D1-k2-14: the fix must also change the `tests/features.py:24874` table.
- D1-k2-16: the finder's 26 h limit is a fix design choice, not a measured threshold.
- D1-k3-1: high (silent permanent loss, rare trigger): 4/4 seeded documents lost after one transient base-Store read error + one save; 0/4 without the fault.
- D1-k3-5: `pump_arbiter._write` not driven (covered by reading only).
- D1-k3-9: only setups without an ECL110 state read-back are affected; `tests/guard_pins.py` 606/606 passes with the fix applied (no pin either way).
- D1-k3-10: extra seam — the heat-energy key is affected too. D1-k3-11: `predicted_savings` also inflated. D1-k3-12: the `start_floor` OverflowError arm is a separate seam not cleared by the isfinite fix.

## Not done
- D1-k2-1: the 2277-mutant `store_fuzz --n -600` sweep was not re-run (cost); null control taken from the healthy-disk arms.

## Method caveats
Shared 4-CPU box, load1 0.4–3.1 during runs. Every verdict rests on counts/values, not timing; the D1-k3-13 CPU figures
(3–3.6 s at 32k chars; log-log slope 1.76–2.05 vs 1.0 null) and the D1-k1-2 MB figure are provisional.
Test-gap step (lens 2 step 4): no finding is a test-gap claim; n/a throughout.
