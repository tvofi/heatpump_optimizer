Question: the ruling's stop condition (A) is met. No five-start set that replaces the DHW path's guess anchors with the thermostat's both closes D0-s1-01 and passes tests/features.py's flat-fee null control on all four kernels. Which of these do you rule? (1) Re-anchor the two-zone DHW set only and keep main's single-zone set (variant m below: closes both finder cells, flat unmoved, five starts, the null control untouched because its scenario is single-zone). (2) Accept a tree that fails the null control on Nehalem. (3) Close the group as not fixable within main's work.

Seat: fixer-r11-reintake-dhw-seeds-r2, group R11-REINTAKE-dhw-seeds, PR #4174. Code tip 5fbc6138c2d9df42fadf14cbfd94a5ae0a94e9c2 on refs/heads/handoff/r11-reintake-dhw-seeds-r2 (variant b below, the ruled replace; tests/stress.py and tests/stress_budgets.json byte-identical to merge base 578ebe43c3, which equals origin/main 7a0615c593 for both files). No budget raised, no stress row, no CPU re-record.

The refusing command (the null control's own arithmetic, driven alone: golden flat scenario, optimize() with and without +0.25 on every price, kWh per half-day, rule day and night each at most +0.5 over the no-fee plan):
    OPENBLAS_CORETYPE=Nehalem PYTHONPATH=tests/hastub python3 fee_null.py
    FEE_NULL FAIL day 42.97 -> 41.97 night 18.78 -> 19.35 obj 91.208254 / 109.347722
Control: the merge base 578ebe43c3 on the same box: FEE_NULL PASS day 42.97 -> 41.99 night 18.78 -> 18.72 obj 91.208254 / 109.396637.

The starts. Main's DHW set: [guess, PR(G), headroom/2, PR(0.35 G), all-off], G the guess energy, E the thermostat demand cut to the headroom, PR the bang-bang price-ranked seed. Every variant below has five starts on both zone counts (n=5 measured) except g.
First DHW-path space multi-start, f at production's x (the race.py f_prod; main winter_typical 88.534453, winter_moderate 107.087218, two-zone flat 108.632169, single-zone flat-48h 166.536939):
- a [G, PR(E), H/2, PR(.35E), off]: 87.776365 / 107.087218 (open) / 108.877598 (+0.245) / 166.536939. Fee null: SkylakeX, Haswell, Sandybridge PASS, Nehalem FAIL (night 18.78 -> 19.35).
- b (this code tip; two-zone [G, PR(E), PR(.35E), PR(.2E), off], one zone [G, PR(E), PR(.35E), H/2, off]): 87.776365 / 106.856303 / 108.877598 (+0.245) / 166.536939. Fee null: Nehalem FAIL, the other three PASS.
- c [G, PR(E), H/2, PR(.2E 2z | .35E 1z), off]: 88.817030 / 106.856303 / 108.877598. Nehalem FAIL.
- e [G, PR(E), reference, PR(.35E), off]: 87.776365 / 107.117280 / 108.750686 / 167.041904. Nehalem FAIL (day 42.97 -> 46.65).
- i [G, PR(E), H/2, PR(.35G), off]: 88.534453 / 107.087218 / 108.877598. Nehalem FAIL (day 42.97 -> 43.91).
- j and k (PR(G) kept, PR(.35E) in place of PR(.35G); k also PR(.2E) in place of H/2 on two zones): k 87.776365 / 106.856303 / 108.632169 / 166.536939. Fee null: Nehalem FAIL for both.
- m (two-zone as k, single zone main's set): 87.776365 / 106.856303 / 108.632169 / 166.536939. The fee null scenario's starts are main's, so it reads main's figures (Nehalem PASS measured with main's set at the head code).
- g (b plus H/2 on two zones): six starts, over main's count.
Driver: the first call's objective at the returned x, golden.make(dhw=True, two_zone=..., price_profile=...), the cells optimality.py's D0-s1-01 section uses; winter_moderate at main matches race.py's f_prod to 6 digits.
Reading: every single-zone set that holds a thermostat anchor (a, b, c, e, i, j, k) fails the null control on Nehalem; the fee solve reaches a lower objective than main's (109.347722 against 109.396637) and the no-fee solve does not move (91.208254), the same basin effect as round 1's question (A). The single-zone null cannot be passed by a thermostat-anchored set at five starts in what I measured; only m, which leaves one zone alone, passes it.

Sweep, r11_dhw_seeds_sweep.py cells (64 DHW cells, shipped objective vs main, delta under 1e-6 same; CPU provisional, shared 4-core box): b down 15 / up 10, sum -0.884, cpu 115.8 s vs 121.9; k down 9 / up 9, sum -1.095; m down 6 / up 3, sum -0.758, cpu 117.4 s.
Stress work, m against the merge base, stress.capture_work_rows under OPENBLAS_CORETYPE=SkylakeX, 54 rows: largest ratio 1.215x (winter/tariff+pv+cycle evals 1142 -> 1388), under the 1.80x factor; no row over it. Plans moved on 18 rows, both ways: shoulder/tariff+cycle 18.790695 -> 20.924468 (+2.13), winter_extreme/2z/dhw +0.372, winter/2z/dhw -0.603. b's and the other variants' work rows were not captured.
Not measured at this stop: the owner replay cost (owner-2026-10-30-away.json, ~25-50 min per side), golden drift claims, the mutation proof, prepr.sh. The tip's tests/features.py cold-start check and tests/optimality.py's D0-s1-01 section still describe the earlier nine-start set and are not updated; optimality.py at variant a read FAIL on winter_moderate (+0.230915) and flat (+0.245429).

---

Second stop: `bash tools/audit/seat/body_push.sh r11-reintake-dhw-seeds-r2 BODY.md` refuses the code tip 5fbc6138c2 with PREDICTOR. Its last lines:

    CI PREDICT: a STALE PIN's file under tests/mutation_ledger/ is deleted by hand; `mutation-autofix` never drops one, and pins the edited line afresh once it is gone
    CI PREDICT: 2 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites
    CI PREDICT: 1 predicted red(s) on ledger against 578ebe43c3ae -- repair before the handoff; the lines above name each arm's repair
    body_push: REFUSED PREDICTOR
    body_push: refused body kept at handoff-wip/r11-reintake-dhw-seeds-r2-body bae70c007c03a94727c80997498a6e7b52b528d0

The stale pins are round 1's four `_space_starts` sites, whose lines this tip rewrote. The body cannot repair them. Re-pinning them, the features.py cold-start check and optimality.py's D0-s1-01 section belong to whichever seed set the orchestrator rules, so none was touched here.
