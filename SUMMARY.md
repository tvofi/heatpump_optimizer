STATUS: FINAL

# R12 pre-intake — D1 judge

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Input: `r12pre/find/D1-k1` (3), `-k2` (16), `-k3` (13) — 32 findings; verdicts `r12pre/verify/D1-L1`, `-L2`, `-L3`. Deduped against the already-judged `r12pre/judge/D4`, `D5`, `D8`, `D10`, `D15`, `D16`, `D17`.

## Rulings
- real: 29 findings, filed as 28 issues (`D1-k2-10` and `D1-k3-3` grouped: same seam, `_fetch_tibber_prices` / `pull_prices` acceptance, and the same coverage-check fix; each one's perturbation is that check).
- duplicate: 2. `D1-k1-2` is a duplicate of the D10 issue "[D10] Unloaded entries' coordinators stay alive via pump_arbiter wiring". `D1-k3-9` is a duplicate of the D16 issue "[D16] heat_curve.publish answers True on a failed send; the displace is not retried".
- void: 1. `D1-k3-8` is a stub artefact. The judge re-run reproduces it in FakeHass (0 rows adopted on the imperial and km/h arms; 48 rows when perturbed). But HA 2026.12 builds the `weather.get_forecasts` reply through `WeatherEntity._convert_forecast`, which runs `dict(row)` per row, so a non-dict row never reaches the integration (the integration's only forecast read is through that service). L2 and L3 refuted on the same ground.
- security/privacy dropped: 0.

## Severity: 5 high, 9 medium, 14 low across the 28 issues
Changed from the finder: `D1-k2-2` high→medium, `D1-k2-8` high→medium, `D1-k2-3` medium→low, `D1-k2-5` high→low. The reasons are in `JUDGE.json`.

## Judge measurements (load1 0.3–0.9, thread_factor 1.000; every metric a count or value, not a timing)
Re-run: `D1-k3-8` (refuted: baseline and perturbed). Spot-checks of confirmed findings: `D1-k1-1`, `D1-k2-1`, `D1-k2-8`, `D1-k2-10`, `D1-k2-12`, `D1-k2-13`, `D1-k3-1` (ex3-2 and ex2-2) and `D1-k3-3`. Each reproduced the finder's numbers exactly. Where the judge also ran the perturbation (k2-8, k2-10, k2-13, k3-1, k3-3), it moved in the stated direction, and every null control held. The other findings rest on three verifier confirmations, each with a real production edit.

## Not done
- The `D1-k2-1` 2277-mutant `store_fuzz.py --n -600` sweep was not re-run (its cost); only `missing_key.py` was.
- The `D1-k1-1` perturbation was not re-run by the judge (baseline only).
