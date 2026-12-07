Mutation-test debt for `custom_components/heatpump_optimizer/sysid.py` (R11-MUTPIN-sysid). This PR builds the approved design (`design/r11-mutpin-sysid` at a15b43a7, `Design review: approve a15b43a718f7765f20413e1372b6cf36cd7209b9`) as one part from origin/main 0718b3c629. It changes tests and the ledger only. No production line changes.

- Lands the 5 drained GUARD_OFF kills of 004f30d3f5 (`seats/sysid` of ea7829e1cc) through `mutation_table.apply_drained(<dir>, HEAD, drain_changed(<head>, HEAD))`, run from `tests/`. All 5 rows were written (036bc6d8, d2773033, e0931a59, ebe7af8b, 72abb7dd: `killed_by: tests/guard_pins.py`), and none was dropped. The 36 box survivors sit one line lower at this base (eccfb611d4 removed one import line). Each keeps its text and anchor, so none moved out of scope and no other PR pinned one.
- Kills 25 of the 36 survivors with a new `# --- R11-MUTPIN-sysid` section of `tests/guard_pins.py`, immediately above `def main()`. It holds 21 checks, registered through `_money_safe` and reported as `R11-MUTPIN-sysid <anchor> …`. Their `killed_by` rows are under `tests/mutation_ledger/killed_by/sysid.py/` (21 anchors).
- Triages 7 anchors (9 sites) `equivalent` under `tests/mutation_ledger/survivor_triage/sysid.py/`: step RETURN_DEL 440ee7e3#3, identify CLAMP_DROP 6d84603f and 79ab3a2f, CMP_BOUND e3918152, 036bc6d8 (×2) and b175344d, and BOOLOP e0931a59. Each row states its argument. 036bc6d8's row also states its measured walk.
- Two more sites are equivalent but share an anchor with a kill: 9174794d's `excursion >= 1e-9` and 0eeb79b8's `/ ua >= 0.10`. Their anchor rows are `killed_by`, and each reason names the second mutant and its status. The ledger holds one disposition per anchor (Carry below). f030484a's `sigma2 >= 0.0` is a third such site, equivalent by its stated argument.
- Retires the 7 sysid.py rows of `tests/mutation_survivors.json`. Each anchor now has a disposition: 79ab3a2f (triage), 8ea824b2, b175344d (triage), 5bc864cc, f55b7c97, f262c256 and 1d68a67f (the last recorded by main's nightly `ci: record nightly kills` f4f215ea after this branch pinned it; retired in the head merge).
- `_sidA1_first_order`'s protocol is split out as `_sidA1_run(seed, sigma_c, cadence_min, gains)`, which returns the finished sid. `_sidA1_first_order` returns its `.result`, and its None case is unchanged. 8ea824b2's check needs the sid's samples. The A1 pins b4f7503c/f6016f6a still pass on the same values.

**Departures from the design, raised here (each is the design's own rule, "a tie is equivalent only once its search fails", applied to its own table):**
- **350 ccc76a52, design `equiv` → killed.** The design measured only a symmetric 1e-12 h step and relax. With `step_hours=1e-12` followed by a 2 h relax at 1e6 kW, the original integrates nothing (the result equals `step_hours=0.0`). The `>=` mutant integrates one 1e-12 h step and moves the prediction 3e-8 K (0.10036209080685765 → 0.10036205953868915). The check asserts `f(1e-12) == f(0.0)` and, as the null, that a 1e-9 h step is integrated.
- **2382 f030484a (`sigma2 >= x1_spread2 / 9`), design `equiv` (measured search) → killed.** Neither side passes through a solve, so dyadic rooms make the tie exact on every kernel. Five alternating STEP rows (20.0/20.5) give three second differences with curvature exactly 0 (`r[i+1] == r[i-1]`), so `sigma2 = 1/6`. The eight delta rows `[20, 20.5, 20, 20.5, 20, 16.75, 19.25, 20]` have variance 21/16, so `x1_spread2 / 9 = 1/6` too. The original returns `fit gave implausible signs` and the mutant returns `sensor noise dominates the excursion`. In the null, 19.75 in the last delta row makes both refuse as noise.
- **2590 0eeb79b8 a, mechanism.** The design said the heat-sink house runs "otherwise A1's plant" through the protocol. Through the protocol that house aborts on excursion (19.548 °C against a 19.7 °C floor) before identify is reached. The check therefore records the same plant's noise-free series directly: 3 settle, 4 step at 4.5 kW, 4 relax, 30 min apart. On that series the original completes with gains clipped to 0.0, and the mutant refuses (`sensor drift collapsed into heat-loss`).

D12 combination matrix: the diff is tests and the ledger only, so no D12 axis changes behaviour. Buffer, secondary heat, mixing valve, DHW, control surface, every optional sensor, emitters, zones and cooling are all **unchanged**. sysid.py is byte-identical, so unconfigured keys behave as before and goldens are byte-identical. The checks exercise the single-zone, non-throttling cell (`_two_zone_plant` None, no mixing valve). None of the 36 sites sits on a two-zone or throttling branch.

## Head

`e941ce92c0210ab6ad1c782e2ca2ce12a980d3c2` is a 2-parent merge of the previous head `9fd7a5f24fd580aa09b3d656031ea90efa034ca9` and origin/main `7a0615c593c0398ae16c68a32314ece1196a5b63` (measured 2026-12-07T08:53Z). It is a conflict repair: `git merge-tree --write-tree origin/main 9fd7a5f2` reported a content conflict in **`tests/mutation_survivors.json`** only. Resolution, by a three-way key merge over the merge base f119b8260f: every row main holds is kept (163, including the 37 main added), the 6 rows this branch retired stay retired, and main's newly recorded row `sysid.py:SystemIdentification._size_step_power CLAMP_DROP 1d68a67f` is retired because this branch's `killed_by/sysid.py/SystemIdentification._size_step_power.CLAMP_DROP.1d68a67f.json` pins it, as `mutation_table.record_survivors` retires a pinned anchor. No row is edited by both sides. The file is written by `mutation_table.survivors_text` (canonical form), has no conflict markers, parses as JSON with no duplicate keys, and holds 156 rows (163 − 6 − 1). `git diff 7a0615c593...HEAD -- tests/mutation_survivors.json` removes exactly the 7 sysid.py rows. No other file differs from either parent beyond its own side; sysid.py and `tests/guard_pins.py` are byte-identical between f119b8260f and 7a0615c593 (`git diff --stat` prints nothing), so the code under review is unchanged.

Earlier heads: `9fd7a5f2` merged origin/main f119b8260f automatically; `8dda25b2` resolved a `tests/guard_pins.py` conflict with main's `_lgm_pins()` (`R11-MUTPIN-legionella`) loop by keeping both loops, sysid first.

**Mutation proof re-run at the merged head** e941ce92 (the merge touches the survivor record these pins retire): `python3 tools/audit/seat/mutant_run.py --spec <33 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`, the spec built from `mutation_table.inventory([sysid.py])` filtered to the 26 anchors this branch's `killed_by/sysid.py/` rows name (the 21 new + 5 drained), each mutant the inventory's own old→new (the preceding line added where `old` recurs). It prints `SURVIVED NULL`, 30 `KILLED` and 3 `SURVIVED`, rc 0. The 3 survivors are exactly the three equivalent second mutants on shared anchors stated above: `2382 f030484a` `sigma2 >= 0.0`, `2552 9174794d` and `2590 0eeb79b8` `/ ua >= 0.10`; their siblings `2382 >= x1_spread2`, `2552` and `2590` first mutants are KILLED. The 5 drained GUARD_OFF pins (72abb7dd, ebe7af8b, d2773033, 036bc6d8, e0931a59) are now re-driven and KILLED.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <25 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` at 2ccfb8c2 (the first commit; the head commit only rewraps two comments). Each mutant is the site's own `inventory` old→new. For 927 and 1978, whose line text recurs, the preceding line is added so that `old` occurs once:
```
mutant_run: per-mutant timeout 76s = max(60, 3 x max(tests/guard_pins.py recorded 25s, this host's baseline 8.0s))
SURVIVED NULL
KILLED 151 CMP_BOUND 7e3f92fd :: if ua < 1e-9 or capacity <= 1e-9:
KILLED 151 CMP_BOUND 7e3f92fd :: if ua <= 1e-9 or capacity < 1e-9:
KILLED 161 CLAMP_DROP f55b7c97 :: peak = (abs(after_step - baseline))
KILLED 350 CMP_BOUND ccc76a52 :: while remaining >= 1e-12:
KILLED 881 CMP_BOUND 32465940 :: if np.isfinite(next_cost) and next_cost <= cost:
KILLED 883 CLAMP_DROP eb89783b :: damping = (damping * 0.3)
KILLED 887 CMP_BOUND 5bc864cc :: if not accepted or float(np.max(np.abs(delta))) <=
KILLED 925 CMP_BOUND f262c256 :: if ua < 1e-6 or room_cap <= 1e-6:
KILLED 925 CMP_BOUND f262c256 :: if ua <= 1e-6 or room_cap < 1e-6:
KILLED 927 CMP_BOUND ebe7af8b :: if not (-0.5 < gains_kw <= 2.0):
KILLED 927 CMP_BOUND ebe7af8b :: if not (-0.5 <= gains_kw < 2.0):
KILLED 1111 CMP_BOUND 7e1c5191 :: if not np.isfinite(var_ua) or var_ua <= 0.0:
KILLED 1256 CMP_BOUND 950dc213 :: hold = (baseline - r0) / (r1 - r0) if abs(r1 - r0)
KILLED 1925 CLAMP_DROP 1d68a67f :: cop = (cop)
KILLED 1945 CMP_BOUND 3896349a :: return peak < bound and final <= bound
KILLED 1945 CMP_BOUND 3896349a :: return peak <= bound and final < bound
KILLED 1956 CMP_BOUND 508ee035 :: while hi - lo >= 0.01:
KILLED 1978 GUARD_OFF d11be060 :: if False:
KILLED 1992 CMP_BOUND 99ddf8d0 :: and abs(room_temp - base) >= self.config.max_excur
KILLED 2050 CMP_BOUND d7b0d9bd :: dt = utc_elapsed_seconds(rows[-1].when, rows[-2].w
KILLED 2197 GUARD_OFF 9ba168ba :: if False:
KILLED 2362 CMP_BOUND 8ea824b2 :: if h_prev < 1e-6:
KILLED 2382 CMP_BOUND f030484a :: if sigma2 > 0.0 and sigma2 >= x1_spread2 / 9.0:
KILLED 2552 CMP_BOUND 9174794d :: if drift_c_per_h is not None and a.shape[1] > 4 an
KILLED 2590 CMP_BOUND 0eeb79b8 :: if ua_ss >= 0.0 and abs(ua_ss - ua) / ua > 0.10:
rc=0
```
**Each kill is its own check's.** A scratch in-process driver (a scratch probe, not in the tree) execs each of the 36 mutated sysid.py sources as a fresh module and runs `_sidM_pins()` against it. Every one of the 25 kills fails exactly one check, the one named by its anchor (e.g. `350 → ['ccc76a52']`, `2382 >= x1 → ['f030484a']`), and the other 11 fail none. **Alive before:** these 36 are the box's `seats/sysid/survivors.txt`, measured SURVIVED against every closure driver at 004f30d3f5. sysid.py at this base differs from that tree by one import line. The 5 drained pins are the box's measurement (`pins.json`, `drain.log`) and are not re-driven here.

## Null control

The NULL mutant (no edit) SURVIVED the run, so each kill comes from its edit. On the unmutated head before this merge, `tests/guard_pins.py` printed `ALL 465 GUARD PIN CHECKS PASSED` (base 0718b3c629: 444); at the merged head it prints `ALL 479 GUARD PIN CHECKS PASSED`, of which `R11-MUTPIN-sysid` lines are 21 (`PYTHONPATH=tests/hastub python3 tests/guard_pins.py | grep -c R11-MUTPIN-sysid`; at origin/main, which lacks the section, the same grep prints 0), so every new check passes on the unmutated tree. Within the checks, each boundary pin carries its own null input past the boundary: 2e-6 UA reaches the band refusal, 2.01 kW gains are refused, a 20.75 °C move is over the excursion, s_noise 0.1 gives a finite positive half-width, a 1e-9 h step is integrated, and a 19.75 °C delta row refuses as noise.

## Figures

- sysid.py unpinned sites, base 41 → head 0: `cd tests && for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 mutation_table.py --list $k; done | grep -c 'UNPINNED custom_components/heatpump_optimizer/sysid.py'`. The base reading is the count's own control: it equals 5 drained + 36 survivors, the box's `pins.json` and `survivors.txt`.
- All modules, same command with `grep -c UNPINNED`: base 982 → head 941 (−41). Only sysid.py moved.
- Kill rate: 30 killed / 41 in scope (5 drained, 25 new); equivalent 11 (9 under 7 `survivor_triage` anchors, 2 under `killed_by` anchors 9174794d/0eeb79b8); gap 0. Sites in scope are the base's UNPINNED sysid.py rows of the command above.
- Survivor register rows for sysid.py: `grep -c 'heatpump_optimizer/sysid.py:' tests/mutation_survivors.json` at merge base 7a0615c593: 7 → head e941ce92: 0 (previous base f119b8260f: 6).
- 036bc6d8 measured walk (scratch probe): a noise-free series with UA/C near 1e-6, walking one room reading 3000 ulps upward, crosses the bound (both refusals seen) with 0 inputs where the original and either mutant disagree. Over a 400-ulp walk, solved UA/C moves a median 4.5e7 ulps of 1e-6 per input ulp.
- 0eeb79b8 `/ ua >= 0.10` measured walk (scratch probe): the last settle power was bisected to adjacent floats (3.6959430403294373 completes, 3.6959430403294378 refuses). In 1500 ulps either side, the original and the mutant agree at all 3000 inputs. The null is the original's own flip across those two floats.
- Scope at the merged head e941ce92, merge base 7a0615c593: `python3 tests/closure.py select --diff 7a0615c593` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/guard_pins.py` (`ALL 479 GUARD PIN CHECKS PASSED`, 21 `R11-MUTPIN-sysid` lines), `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2899 ENTITY CHECKS PASSED`), each run with `PYTHONPATH=tests/hastub`, rc 0. At 8dda25b286 the same select named the same three scripts: guard_pins 479, doc_claims 449, entities 2898.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (at the merged head e941ce92).

## Red checks

none

## Forward-carry

- The ledger holds one disposition per anchor, but `pin_reverification` re-drives per site. On the shared anchors 9174794d, 0eeb79b8 and f030484a, an equivalent mutant therefore sits beside a live kill, and a nightly draw of that site will print PIN NOT REPRODUCED. A `survivor_triage` row would misstate the kill. Per-mutant verdicts on a shared anchor are `tests/mutation_table.py`'s to add. Carry: R11-MUTATION-SURVIVOR-ROUTING
- D12: no axis reached by a test-only diff. Carry: dismissed: no D12 gap reached by a test-only diff

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


