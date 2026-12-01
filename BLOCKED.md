# R11-OWNER-BOOST-DURATION: the restated tail walk's perturbation is blind on this machine

Question: The round-3 ruling (design-verdict eb315cf479) gates on a perturbation: "`basecap` on `240x1` must FAIL the same bound", where the bound is `|C(120x1, full)|`. On every arm remedy A reaches, `basecap` is the full 12 h tail, because each boosted sum passes two hours. The `press_240x1_basecap` row is byte-equal to `press_240x1_full`, so the perturbation only asks whether full-tail 240x1 leaks more than full-tail 120x1. That holds on the reviewer's machine (0.0044 > 0.0029) and fails here (0.0012 < 0.0052), so the harness exits 1 at the head with BOUND passing and the null control SEEING. Which perturbation should the harness gate on? (a) `none` on `240x1` must FAIL. That is the tail under test removed on an arm remedy A reaches; here C +0.0548 against the bound 0.0052, so it is seen. (b) A policy that shortens remedy A's tail on arms past two hours (for example remedy A at half its slope), measured before it is adopted. (c) Some other perturbation, or none, the BOUND and null control alone gating. Nothing is handed off until this is ruled.

## The measurement

`PYTHONPATH=tests/hastub:tests:custom_components python3 -u dev/audit/harnesses/boost_press_tail_walk.py` (default policies `production basecap full none`), run at the head below. Exit 1. Verdict lines, verbatim:

```
NULL CONTROL: none differs from full on 7 press arm(s); |C(120x1, none)| 0.0496 vs bound 0.0052: SEES
BOUND press_10x1_production: C +0.0049, equal to press_10x1_basecap: UNCHANGED
BOUND press_30x1_production: C +0.0079, equal to press_30x1_basecap: UNCHANGED
BOUND press_60x1_production: |C -0.0013| vs 0.0052: PASS
BOUND press_120x1_production: |C -0.0026| vs 0.0052: PASS
BOUND press_10x4_production: |C -0.0031| vs 0.0052: PASS
BOUND press_240x1_production: |C -0.0004| vs 0.0052: PASS
BOUND press_480x1_production: |C -0.0024| vs 0.0052: PASS
PERTURBATION press_240x1_basecap: |C -0.0012| vs 0.0052: PASS (blind)
```

C per press arm on this run (basecap / full / none / production): 60x1 -0.0012 / -0.0012 / +0.0120 / -0.0013; 120x1 -0.0052 / -0.0052 / +0.0496 / -0.0026; 10x4 -0.0001 / -0.0001 / +0.0213 / -0.0031; 240x1 -0.0012 / -0.0012 / +0.0548 / -0.0004; 480x1 -0.0031 / -0.0031 / +0.0286 / -0.0024.

Why the perturbation is not a perturbation, by rule rather than by one instance: for each of `60x1`, `10x4`, `240x1` and `480x1`, the `WALK press_<arm>_basecap` line was compared with `WALK press_<arm>_full` (worst, final, C and the daily rows), and each pair is EQUAL. `120x1` is EQUAL as well. On the reviewer's figures in eb315cf479 the basecap and full columns are also equal on every one of those arms. The round-10 cap gives the full tail from two hours on, and these arms' sums reach two hours. The perturbation therefore compares two `full` arms, and which one leaks more is a property of the solve's floats, which differ across BLAS builds (CLAUDE.md rule 3).

One further correction: eb315cf479's "Remedy A leaks less boost heat than the round-10 cap on every arm it reaches" does not reproduce here. On `60x1` (|-0.0013| against |-0.0012|) and `10x4` (|-0.0031| against |-0.0001|), production's C is larger than basecap's, and both are inside the bound.

## State of the build at the head

The harness is restated as ruled (the `basecap` policy, C, UNCHANGED, the null control and the perturbation). The `PRODUCTION` equality check now runs only beside `slope6h`, because with `full` as the reference it fails remedy A by construction. After 8ba7f09e0a, prepr.sh refused four things, and this head repairs two of them in the tree:
- `tests/doc_claims.py` was 3 of 447 red: `set_boost` was missing from docs/configuration.md, and `services.py`'s docstring stated 15 services. It is now ALL 447 PASSED.
- The D6 claims register (`dev/audit/rounds/round4/D6/claims.py`) read claims_false=2. `set_boost` joins its SCHEMAS catalogue; the configuration.md service count, entry_id count, table row and paragraph are fixed; claims_false is now 0.
- `tests/boost_duration.py`'s helper `_hours`, which shared a name with `heat_energy._hours`, is renamed to `_rounded_hours`.
- The body draft carries `## Unpinned sites` (21 sites) and `## Red checks` (`budget-raise-gate`, `mutation`).

Everything else is as BLOCKED.md at 8ba7f09e0a states, re-run here: `tests/boost_duration.py` 42 of 42, `tests/block_duty.py` 161 of 161, `node tests/card.mjs` all passed, card_drift 6 moved and claimed with 44 identical, `boost_duration_mutants.py` MUTANTS as expected (M0 clean), `score.py --diff f2d001c5ba` dS +0.0000 NULL, and `tests/structure.py` passed.
