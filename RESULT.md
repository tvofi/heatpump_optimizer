INCOMPLETE: no blocking point at 86c74f6cb84497615ad2489d2aa90ad60db02a8c, but the brief asks exit 0 of harness_headers.py before the word merge and this box cannot give it
Seat: 81742fe4640b

Open, the only thing between this and merge: harness_headers.py at the head, exit 0 on a host of normal speed (the pull request's own fast job runs it). Here 122 of 123 pass, exit 1, run alone: every RESULT matches, and sysid_estimator_frontier.py costs 299 and 314 CPU-s against 240. The unchanged base costs 281 alone, over the limit too; of the changed modules the script loads inputs.py only, and never calls the changed function. The host probe reads 57 to 68 s against 22.4, past the 2.5 at which the suite widens its limit.

Base 4c865d50d1; merges cleanly with main; no version, notes, golden or claim file touched. My harness is my own (harness/ on this ref): driven setup form, own weather and prices, own minute-step plant for radiator zones, the product's model as the plant behind a tank or valve.
- Form: zone two really at 18.0, the base's plan starts it at 21.0 and stays 2.7 K off; the head starts it at its thermometer's 18.0.
- Update: a house run 9 h on v12.0.0, its stored entry and stores loaded: first plan 19.6 (base) / 17.9 (head) for a true 17.9; under 19 C for 3.0 / 0.75 of 3 h; no error.
- Silent thermometer: unavailable from hour 2, the zone goes on from its estimate without a jump (19.1, then 19.25; 0.8 K too warm after 4.5 h). Frozen: the old value holds for the six hours the product allows any room, then the estimate. One of two silent: the other one.
- Sunny claim HOLDS, so it is accepted. 36 h, 1 kW of sun on zone two; mean of zone one / two in C, starts. -3 C: base 20.26 / 20.95, 20; head 19.82 / 20.51, 20; base with a hand-written sensor 19.84 / 20.53, 26. +1 C: 20.23 / 20.92, 17; 19.82 / 20.51, 17; 19.79 / 20.49, 17. The cooling is 0.41 to 0.44 K in my sunnier house, not 0.09 to 0.15. Lowest: zone one 18.93 (0.25 h), sensor base 18.97, floor 19. Power bought falls 7 to 11 %.
- Null: one zone, two floors, two and three zones without thermometers, zones with a sensor, cooling: base and head equal to the hash. The valve house without thermometers repeated itself here: base twice and head, one hash. Its plan inputs, old rule beside new: 10 of 10 reads and carries equal (two tanks 6 of 6); control with thermometers 0 of 4 reads, 1 of 4 carries.
- Matrix, zone two from 18.0, 8 h, hours under 19 C, base / head: three zones 8.0 / 0.75; valve, two tanks, combi 1.0 / 1.0, zone two 0.16 to 0.24 K warmer on average. Cooling plans 0 kWh on both.
- Mutants: 8 of mine, 8 killed by named checks; the unmutated section is green.
- Exit 0 at the head: entities.py 3533, doc_claims.py 493, features_model.py 1228, stress.py 139 (with other runs beside it), structure.py ratchet passed, features.py 6456, features_inputs.py 424, features_surface.py 1482, env_drift.py --all 57 with no drift; harness_headers.py is the open line above
- A first features.py run was red on one check: my own search path, equally red on the base; the count above is a whole rerun with the gate's path.
- caused_by: #5023 (the zone pages, which store no sensor), not the tool's #4923 (the reader, right for the data of its day).
Docs: a zone starts at its rooms' mean, the first at the indoor sensor | zone, thermometer, sensor, rooms, no_sensor | none

## Findings
- Note: body: "no learner changes what it takes" is not exact: with no replay yet (first cycle after a start) the house learner opens zone two at the reading, 18.0, where the base opened it at 21.0; that is nearer the truth. Carry: dismissed: wording only, and the change is the better value
- Note: body: the sunny figures are one house's; mine cools by up to 0.44 K, also equal to the sensor base. Carry: dismissed: same behaviour as a measured zone
