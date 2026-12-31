# Reproducers

Base commit: 9fdad610. Run each command from the repository root, with `harnesses/` replaced by where this folder is, and with this environment:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components

Exit codes are listed as fault / control; a single number is a script with no control arm. c/attack_A.py also reads commit 99dfd93331 from git. The .js scripts and d/repro need node.

| script | row it shows | fault command | control command | exit codes seen | headline numbers |
|---|---|---|---|---|---|
| a/s4653_whatif_caps.py | a L1 (fuse guard) | `python3 harnesses/a/s4653_whatif_caps.py` | `python3 harnesses/a/s4653_whatif_caps.py null` | 1 / 0 | what-if delta 3.99 (live 22.39, what-if 26.38); null 0.0 |
| a/s4653_whatif_caps.py | a L1 (capacity curve) | `python3 harnesses/a/s4653_whatif_caps.py capacity` | `python3 harnesses/a/s4653_whatif_caps.py null` | 1 / 0 | delta 2.41 (live 23.97, what-if 26.38) |
| a/s4655_mirror.py | a L2 | `python3 harnesses/a/s4655_mirror.py` | `python3 harnesses/a/s4655_mirror.py null` | 1 / 0 | 1.767 kWh uncommanded; control 0.000 |
| a/s4655_arbiter.py | a L2 | `python3 harnesses/a/s4655_arbiter.py` | `python3 harnesses/a/s4655_arbiter.py null` | 1 / 0 | 0.62 kW hot water: writes only Heating; control writes DHW then Heating |
| b/e2e_dhw.py | b setup Hot water step | `python3 harnesses/b/e2e_dhw.py` | `python3 harnesses/b/e2e_dhw.py --control` | 1 / 0 | planned before True, after False |
| c/live4480_huge.py | c 4480 huge value | `python3 harnesses/c/live4480_huge.py` | `python3 harnesses/c/live4480_huge.py control` | 1 / 0 | 1e12 admitted by 5 stores; control none |
| c/live4502_fee.py | c 4502 fee entity | `python3 harnesses/c/live4502_fee.py` | `python3 harnesses/c/live4502_fee.py control` | 1 / 0 | 197 absurd published values; control 0 |
| c/live4502_export.py | c 4502 export entity | `python3 harnesses/c/live4502_export.py` | `python3 harnesses/c/live4502_export.py control` | 1 / 0 | 1 (pv.export_price 1e12); control 0 |
| c/t4502.py | c 4502 fee | `python3 harnesses/c/t4502.py fee 1e12` | `python3 harnesses/c/t4502.py fee_null` | 1 / 0 | 197; control 0 |
| c/t4502.py | c 4502 export | `python3 harnesses/c/t4502.py export 1e12` | `python3 harnesses/c/t4502.py export_null` | 1 / 0 | 1; control 0 |
| c/live4484.py | c 4484 raw-read choices | `python3 harnesses/c/live4484.py` | `python3 harnesses/c/live4484.py control` | 1 / 0 | TypeError on 4 keys; control ok |
| c/live_measured_heat.py | c C1 thermal power | `python3 harnesses/c/live_measured_heat.py thermal` | `python3 harnesses/c/live_measured_heat.py thermal control` | 1 / 0 | plan 4.88 vs 56.1 kWh, slab 411.3, COP 3000 |
| c/live_measured_heat.py | c C2 flow meter | `python3 harnesses/c/live_measured_heat.py flow` | `python3 harnesses/c/live_measured_heat.py flow control` | 1 / 0 | plan 5.56 vs 56.91 kWh, slab 1503.3 |
| c/live_measured_heat.py | c C3 room-source power | `python3 harnesses/c/live_measured_heat.py room` | `python3 harnesses/c/live_measured_heat.py room control` | 1 / 0 | plan 5.18 vs 60.62 kWh |
| c/realistic.py | c follow-up 1, fee | `python3 harnesses/c/realistic.py fee` | - | 0 | no exit convention; 4.5 SEK/kWh: space 1.3 vs 14.4 kWh, no issue raised |
| c/realistic.py | c follow-up 1, export | `python3 harnesses/c/realistic.py export` | - | 0 | 4.5 SEK/kWh: 5.41 kWh moved, no issue |
| c/realistic.py | c follow-up 1, import (control entity) | `python3 harnesses/c/realistic.py price` | - | 0 | 12000: no plan (UpdateFailed) |
| c/attack_A.py | c adversary A (patch holds) | `python3 harnesses/c/attack_A.py` | - | 0 | 20000 specs, 0 violations; Monday off hours 0.0 main, 4.0 patch |
| c/attack_A_card.js | c adversary A, card | `node harnesses/c/attack_A_card.js` | - | 0 | card reads the dayless range as daily |
| c/attack_B.py | c adversary B (patch holds) | `python3 harnesses/c/attack_B.py` | - | 0 | violations []; dhw_enabled=True plans 3.52 kWh |
| d/repro/r_4458.py | d #4458 residue | `python3 harnesses/d/repro/r_4458.py` | `python3 harnesses/d/repro/r_4458.py --control` | 1 / 0 | mode 'Heat + DHW' vs 'DHW (Hot Water)' |
| d/repro/r_dayless.py | d F1 | `python3 harnesses/d/repro/r_dayless.py` | `python3 harnesses/d/repro/r_dayless.py --control` | 1 / 0 | server Monday [] vs card 06-08 |
| d/repro/p_card_windows.py | d F1 overlap consequence | `python3 harnesses/d/repro/p_card_windows.py` | `python3 harnesses/d/repro/p_card_windows.py --control` | 1 / 0 | 26 of 3000 overlap verdicts differ, 0 unexplained; control prints the same, only the exit rule differs |
| d/repro/r_boost_off.py | d F2 | `python3 harnesses/d/repro/r_boost_off.py` | `python3 harnesses/d/repro/r_boost_off.py --control` | 1 / 0 | Off: boost published, no service calls; auto: 4 calls |
| d/repro/r_card_timezone.py | d F3 | `python3 harnesses/d/repro/r_card_timezone.py` | `python3 harnesses/d/repro/r_card_timezone.py --control` | 1 / 0 | London card false, server true |
| e/r_target.py | e E1 | `python3 harnesses/e/r_target.py nan` | `python3 harnesses/e/r_target.py 21.5` | 1 / 0 | nan target, weight nan, next plan None; 21.5: weight 5.0 |
| e/r_peak.py | e E2 | `python3 harnesses/e/r_peak.py` | `python3 harnesses/e/r_peak.py 4500` | 1 / 0 | billed 65.53 kW vs 4.50 |
| e/r_power.py | e E3 | `python3 harnesses/e/r_power.py` | `python3 harnesses/e/r_power.py 2000 W` | 1 / 0 | 32.77 kWh vs 1 |
| e/r_solar.py | e E4 (65535) | `python3 harnesses/e/r_solar.py` | `python3 harnesses/e/r_solar.py 500` | 1 / 0 | solar gain 321.1 kW, detector trips; control no trip |
| e/r_solar.py | e E4 (lux) | `python3 harnesses/e/r_solar.py 50000 lx` | `python3 harnesses/e/r_solar.py 500` | 1 / 0 | gain 245 kW, trips |
| e/r_fee.py | e E5 export price | `python3 harnesses/e/r_fee.py pv_export_price_entity 1e300` | `python3 harnesses/e/r_fee.py pv_export_price_entity 0.3` | 1 / 0 | 0.0 kWh planned, baseline 8.6e300; control 16.43 kWh |
| e/r_fee.py | e E6 grid fee (UNCLEAR) | `python3 harnesses/e/r_fee.py grid_fee_entity 1e300` | `python3 harnesses/e/r_fee.py grid_fee_entity 0.3` | 1 / 0 | baseline 1.17e300 |
| f/away_ask.py | f F1 | `python3 harnesses/f/away_ask.py` | `python3 harnesses/f/away_ask.py control` | 1 / 0 | monthly_steady 261.74; what-if 12.00 vs after-save 5.81 |
| f/fuse.py | f F2 | `python3 harnesses/f/fuse.py` | `python3 harnesses/f/fuse.py control` | 1 / 0 | what-if cap None vs 3.68; cost_delta -16.56, monthly -503.28 |
| f/differ.py | f F2, F3, F4, F6 | `python3 harnesses/f/differ.py` | `python3 harnesses/f/differ.py control` | 1 / 0 | delta fuse -7.97, pins 0.35, capacity -7.89, free heat 5.1; plain 0.0 |
| f/vvc.py | f F5 | `python3 harnesses/f/vvc.py` | `python3 harnesses/f/vvc.py control` | 1 / 0 | away: draws 0, VVC commanded ON |
| f/leg_clock.py | f F7 | `python3 harnesses/f/leg_clock.py` | `python3 harnesses/f/leg_clock.py control` | 1 / 0 | hours_since [0,0,0] vs [0,24,48] |
