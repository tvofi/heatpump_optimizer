Fix review: request-changes 9c94995739ceb918e219b2812da50e4a81429110
Seat: 22c54259562c
R13-HELP-PAGE step 1, delta fc2b9c5826..9c94995739, against review ...-final (no -d ref exists). B1 to B4 are closed. The repair of B1 brought one new false time.

Blocking
B5. "No update has worked since {read}" names a failed cycle after a boost press. Last good update 00:15, updates failing for 5 h as the product's do (reads, then UpdateFailed), then boost.press as the switch and set_boost do: run_pump, plan, holds, sensors, rooms and your_choice say "since 05:15", and still say so 1 h later. Cause: async_apply_held publishes the payload anew, _build_data_dict stamps input_ages_at with the FAILED cycle's read, and help_page._cycle_facts takes that stamp as the last good update. By the same stamp health_live turns false: an indoor sensor that died in the outage is named before the press and not after it. It is a cold house's own path (boost, then this page), all six languages have it, and -4 has it too. The old head had no such time. Cure: take the time and health_live from a mark only a cycle that succeeded sets, with a check that presses a boost while updates fail. Carry: R13-HELP-PAGE

Closed, by my own runs on the finder's houses.py and real cycles, and by planted faults for B1, B3 and B4
- B1: early stop, sensor back, sensor dying, failure before the reads, pump fault coming and going in the outage: all right. Guards out of holds / sensor_row: 3 / 6 checks red; health_live always true: 1; mode from the payload: 1.
- B2: no sensor named in six languages. B3: 2 delivered + 94 of each of five other verdicts: Shown; 5 of 5: Fine; old test back: 1 red.
- B4: Comfort, Boost, Auto, Economy: Cannot tell at 0 commands, Fine after the first, also without a power switch; old head says Fine at 0 in Comfort and Boost; proof out: 1 red. Null: unchanged copy 0 red.
- 1450 pages (all houses, 5 modes, 5 symptoms, updates good and failing): no Fine while failing, no hole, no raised row. N1, N2, N4 closed by text and run.

script_runs_per_push: YES, raise 76 -> 78 (counted here: main 45+31, head 46+32, -4 the same, so one raise serves all four steps; the full-case row stays 88). help_checks takes 13 s alone and 214 mutants are pinned to it. Payments tried:
- into setup_check (40 s; nearest closure, 6 files against 5): every mutant of either page would run both, and two subjects share one script. Into config_flow_steps (61 s, 33 more files) or features_surface (128 s, 53 more, README and docs among them): page mutants 5 to 10 times slower, and a docs edit would run the page's checks.
- boost_duration into block_duty frees the 2 runs, but 36 mutants go from 1 s to 16 s, for a script that costs 1 s. solar_alignment into open_meteo: its closure grows from 5 files to 164. None makes the tests better.

Steps 2 to 4, delta read: -2 b0b128c1ca nine rows and the report, nothing blocking; -3 6fe5755c7b prices, forecast, notices, its price row has the true start of the failures, so after a press it contradicts B5's rows; -4 afef334cc5 refusals, nothing blocking, 86 checks pass.
Note for the later steps: docs/configuration.md line 388 still says "Thirteen checks" at -4, where the page has 26 rows. Carry: R13-HELP-PAGE
N3 (a hung cycle) stays open as the body says: it needs an age rule. Carry: R13-HELP-PAGE
Docs: since-when wording, language answer, no-sensor frost text | No update has worked, language, troubleshoot, not as expected | none false but B5's own texts
Not run: gate, entities.py whole, env_drift, doc_claims, archscore (the fixer's figures, not re-taken); red history not read.
