# verify-D5-3: audit round 13, D5, seat s3

70 findings: 47 verify, 21 weaken, 2 refute, 0 unresolved.

The finder's total of 354 contradicted units reproduces; on my reading 309 of them are contradicted and 45 are true or only loosely worded.
Helpers gathered code lines for each unit; every judgement and every number is mine. The finder's reason was in view while I read, so the 309 is not a blind count.

## D5-s3-01: verify, medium

- Number: 1 of 6 languages (fi: tap 45, tank 40) (finder's harness re-run: 1 of 6 languages (fi); --fix 0; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: languages whose rendered note, for a real 40 C store, gives a tap figure above the tank figure that feeds it, each figure read from the clause that names tap or tank
- Method: V1: fi_note.py and --fix; V2: v2_small.py, which drives combi_store_text with real ThermalParameters and reads each figure from its own clause
- Attacks: Re-run: 1 of 6, fi; --fix: 0. Mine: fi says 45 C at the tap from a 40 C tank and that 40 C suffices in the tank; the other five say 40 and 45. What the house does wrong: nothing by itself; the plan is unaffected. What the household meets: the one note that warns of a store too cool for the tap says the opposite, so a Finnish reader has no reason to raise the limit and the hot water stays short. How often: only Finnish installs with a combi store held too cool, on every visit to the page. Nothing stops it today: config_flow_steps.py checks that the placeholder and the language exist, not the order of the figures. Null control: the five other languages. No other finding of the unit holds the same fault.
- Reachable: yes: config_flow._combi_store_page_text, in the description of the options pages, language from hass.config.language; no stub symbol involved
- Class: new; nearest N-copy-style (a language breaks its siblings' pattern); seam rule enumerates: partly: all six templates of COMBI_STORE_NOTE, no other per-language template or translation file

## D5-s3-02: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of assistant_flow.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix assistant_flow.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 7 rows for the file, the title says 7. Held against me trying to read them as true: b606f6bc0f On ValueError the body becomes 'Could not build a tuning brief' (558). The banner at 574 is sent unconditionally, so the user is told to copy a prompt that is not shown.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: the banner is shown on the assistant page when no brief could be built
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-03: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of boost.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix boost.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 12 rows for the file, the title says 12. Held against me trying to read them as true: cb05b66d5c RELEASE_COLD fires when _below_plan is True. An unknown room (1372) or a stale plan passed as None (1366) counts as under, so a warm house can get this reason. Checked before RELEASE_STALE.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: the release reason is shown to the user when a boost ends
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-04: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of climate.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix climate.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 2 rows for the file, the title says 2. Held against me trying to read them as true: 97492cc6db The log at 283 precedes the write. async_set_target_temperature raises ServiceValidationError on a comfort-band violation before writing (3322-3324), so a refused target is logged as set.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-05: verify, low

- Number: 6 of 6 units (finder's harness re-run: 6 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of coordinator.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 6, equal to the claim. Perturbation --fix coordinator.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 138 rows for the file, the title says 138. Held against me trying to read them as true: c399bf3d9b The warning is logged by _note_worker_fallback on every fallback (1657). From the 4th consecutive one (n > WORKER_FALLBACK_CAP = 3, 698, 1659) it raises UpdateFailed (1660) and solves nothing in process.; 4f5a274c13 async_update_thermal_params only requests a refresh (4211). The solve runs only when mode is in SOLVING_MODES (3835, const.py:1868: auto, economy). Comfort, boost and off adopt a fixed action (3839), with no optimization.; 2b4ea5d3e5 The warning fires on any first failure (4627). With no forecast ever held (4615), a constant forecast from current state is fabricated (4620), so there is no last forecast to continue on.; and 3 more in evidence.json. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-06: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of defrost.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix defrost.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 3 rows for the file, the title says 3. Held against me trying to read them as true: a0f127d22f The log fires at the 12-sample crossing. If measured is already lower (301-302 return inferred only when inferred is lower), the factor does not move from the logged inferred value.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-07: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of dhw_planner.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix dhw_planner.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 2 rows for the file, the title says 2. Held against me trying to read them as true: c197b56cef Failure at any pass returns best. Pass 1 leaves best None (greedy runs). Pass 2 returns the pass-1 LP schedule (best set at 1411), not greedy.; a378b32639 Exception path returns best. Pass 1: None, so greedy runs. Pass 2: the pass-1 LP schedule, so the message is wrong on the second refinement pass.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-08: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of entry_config.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix entry_config.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 44 rows for the file, the title says 44. Held against me trying to read them as true: fde390de6f Default is weather. Radiation entity is read every cycle regardless of source; the source only gates the Open-Meteo fetch. A default cannot leave it unread.; 95bf2934c9 Default is 0 A. fuse_kw() returns None unless amps > 0, so the default leaves the fuse guard disarmed; it cannot arm one.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-09: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of fault_hold.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix fault_hold.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 2 rows for the file, the title says 2. Held against me trying to read them as true: 61f3ce9147 gate() holds only an OFF (left as leave). An ON returns unchanged, so during a fault hold a switch-on still reaches the pump.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-10: weaken, low

- Number: 8 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of features_inputs.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix features_inputs.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 792 rows for the file, the title says 792. Held against me trying to read them as true: d3c581624b judge_ratio (tracking gate first) runs whenever the COP sensor reading is unobserved, i.e. a dead sensor. Only a live reading skips it. no_cop_reading is refused after the judge.; 20885b7b0d Line 4275 reads floor_return.ok_value: not dhw/buffer/solar and not an inline census read. The check's regex admits floor_return explicitly, so the label's set is wider than the check.; 43dd0c9e66 Stale check iterates _OV_KEYS only. CONF_FLOOR_RETURN_TEMP_ENTITY, whose ok_value the coordinator uses (4273-4275), is not in _OV_KEYS, so it is never tested.; and 5 more in evidence.json. Overturned as true or only loosely worded: ca1fa354a2: the label names the test's own table, which holds 17 callers (len asserted == 17). Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, 17 freeze callers: also D5-s3-59; floor_return read of ok_value: also D5-s3-59; dead COP sensor and draw tracking: also D5-s3-59; every read goes through InputReader: also D5-s3-31, D5-s3-67. Weakened in count, not in severity: 8 of the 9 units are contradicted; low is already the least severity.
- Reachable: developers only: test labels, printed by the suite, never in Home Assistant
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-11: weaken, low

- Number: 1 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of heat_curve.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix heat_curve.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 21 rows for the file, the title says 21. Held against me trying to read them as true: 71b720465e.1 saturated means banded (baseline+delta) left the declared range, not that the range is narrower than the displace. E.g. range 20..90, baseline 89, +5 K: saturated at 90.. Overturned as true or only loosely worded: a0048ccdd5: the last write of the day's budget is reserved for the restore, so the budget is spent when the refusal starts. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault. Weakened in count, not in severity: 1 of the 2 units are contradicted; low is already the least severity.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-12: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of inputs.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix inputs.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 12 rows for the file, the title says 12. Held against me trying to read them as true: 3ccf37fe3a Debug fires for any unit outside temperature/energy/power, including L/min flow and price units. read_flow_kg_s then converts L/min via normalize_flow_kg_s (FLOW_UNIT_TO_KG_S), so a reader does convert.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-13: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: strings of issues.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix issues.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 8 rows for the file, the title says 8. Held against me trying to read them as true: 3219dc1567 Same debug line for every price source. Entity-priced failures are routed through _tibber_fetch_failed as well (coordinator 4487; price_model 1044), so a price-entity install logs 'Tibber'.; 49866fd952 INFO line runs for every price source: _async_read_inputs calls _fetch_tibber_prices then log_price_recovered unconditionally (3918-3919). A price-entity install logs 'Tibber'.; 49866fd952.1 DEBUG line (non-bridged branch) runs for every price source via the same unconditional call at 3918-3919. A price-entity install logs 'Tibber'.. Consequence: no behaviour changes; a user or a developer reads a wrong message. No other finding of the unit holds the same fault.
- Reachable: yes: written to the Home Assistant log or shown from production code, no stub involved
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-14: weaken, low

- Number: 3 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of __init__.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix __init__.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 37 rows for the file, the title says 37. Held against me trying to read them as true: ee1069b259 Below minor 4 the migration also converts a combi store into two tanks via store_as_two_tanks; the 'need only' wording omits this.; c2897bac1f off_restore's unload grace keeps a tuple holding config and the entry's runtime_data past unload, so another object outlives runtime_data.; 5ca015032d The finalize button is appended unconditionally; collection state only sets its availability.. Overturned as true or only loosely worded: 6c104baa54: the returned plan is the one stamped inside an interval; an older one is popped and dropped, as the key's own comment says. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 3 of the 4 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-15: weaken, low

- Number: 18 of 19 units (finder's harness re-run: 19 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of accuracy.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 19, equal to the claim. Perturbation --fix accuracy.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 136 rows for the file, the title says 136. Held against me trying to read them as true: db5e6a86fc measured_heat is metered or flow_heat; flow_heat (flow meter plus both water probes) is measured heat the docstring omits.; 59b71a5a4e _admits receives reads_cop (heat or COP sensor), so a COP-sensor install with no heat reading is also excluded from the probe.; 5430355a66 While the probe is unsettled every row is appended to held, in tolerance or not, so held_intervals is not departures only.; and 15 more in evidence.json. Overturned as true or only loosely worded: f32cf758cd: the prediction is suppressed on a boosted interval; an overlay switched on mid-interval is the edge the tag serves. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, readers of cop_residual: also D5-s3-31. Weakened in count, not in severity: 18 of the 19 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-16: weaken, low

- Number: 2 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of approach.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix approach.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 26 rows for the file, the title says 26. Held against me trying to read them as true: 12aa8a52df Ramp samples are taken only on the first quiet interval (was True, age 0), so only ramp bin 0 fills; later quiet intervals have was False.; 10c83054e0 RAMP_BINS=3 allows ages to bin 2, but only ramp bin 0 is ever written, so the profile keeps no age beyond bin 0.. Overturned as true or only loosely worded: f303fe8874: the comment states the field's layout, which is one deque per bin. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 2 of the 3 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-17: verify, low

- Number: 5 of 5 units (finder's harness re-run: 5 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of arbiter_record.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 5, equal to the claim. Perturbation --fix arbiter_record.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 52 rows for the file, the title says 52. Held against me trying to read them as true: 90c0a62f93 Other modules write ArbiterState fields: frost_hold sets frost_holding, supply_hold sets supply_held, and fault_hold also sets supply_held.; e0db6549c7 The start-hold returns min(base, lift-bound), which equals today's target only with no lift or once the hold has run; the wording compresses that.; fbcf97235d release_supply runs from the restore hook (_supply_restored), which fires when the restore switches the pump on, not only at unload.; and 2 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-18: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of assistant.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix assistant.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 51 rows for the file, the title says 51. Held against me trying to read them as true: 7c5ffff4a3 Zone item values are rewritten through _zone_from_structured, so they are converted, not only renamed.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-19: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of away.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix away.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 52 rows for the file, the title says 52. Held against me trying to read them as true: 567e46e472 The presence picker offers only person/device_tracker/calendar/binary_sensor; input_boolean is dropped by one-shot migration; return_raw is None, so no datetime source.; 19cfc8af14 Returns max(floor, mold floor) then min(..., configured min_temp). A mold floor above the configured minimum is capped to min_temp, so the result can sit below the mold floor.; fec7302a2c _OPT_FIELDS omits max_temp and night_min_offset; the solve reads both (optimizer.py:2841 uses night_min_offset, 2845 returns max_temp). The list is not every comfort number the solve reads.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-20: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of battery.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix battery.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 25 rows for the file, the title says 25. Held against me trying to read them as true: 17987977c8 Unsensed slab fields get model estimates (_propagated_slab) merged into the state by replace(**seeds) each cycle, so they are overwritten with no entity read.; 1c9484a269 With slab_max None the slab cap is comfort_max + 6.0, not comfort_max itself.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-21: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of binary_sensor.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix binary_sensor.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 15 rows for the file, the title says 15. Held against me trying to read them as true: 3ca1888e26 The ventilation freeze applies only to samples in _ROOM_AIR_KINDS; other sample kinds do not get reason 'ventilation' and keep learning.; b55d0d16e8 Without a live reading the house level is the plan trajectory, else rooms.house_c, else the held previous value; the 21.0 seed appears only if nothing was ever read.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-22: weaken, low

- Number: 3 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of boost.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix boost.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 111 rows for the file, the title says 111. Held against me trying to read them as true: 373888c296 Boost writes max(0.1, max_power*0.8); planner ceiling is max(0.1, p_max*0.8, p_min if p_min<=p_max). Equal to 80% only when p_min is not above 80% of p_max.; 6d7d62e0f2 Full block sets heat_pump_on False (as the Off row does) but sets mode 'idle'; the Off row's mode is 'off', so mode is not taken from the Off row.; 8645e93b14 A press on a running boost sets until = now + duration, so a press shorter than the time left moves the end, and freeze_end, earlier.. Overturned as true or only loosely worded: 170dbdddb2: once per cycle is the cadence; a press that runs the same overlay between cycles does not make the sentence mislead. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 3 of the 4 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-23: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of button.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix button.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 18 rows for the file, the title says 18. Held against me trying to read them as true: fc10aa10fb The entity name is 'Learning Finalize Debug Collection' (en.json:3545); the docstring quotes the seventh button without its 'Learning' prefix, unlike the six others.; 75a9540689 The optimize-now press awaits async_optimize_now, which awaits coord.async_refresh() inline; nothing runs off the action there. Only the arm press uses off_the_action (button.py:146).; dfd4b03a8f Reset presses await a store read, do an in-memory reset, then await a save; the diagnose press awaits a worker-process run (coordinator.py:7590). Setters are not one write each.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-24: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of circulation.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix circulation.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 32 rows for the file, the title says 32. Held against me trying to read them as true: 11bddfdc70 async_stop commands SPACE with on=True (run) and the record stores on; the pump is last told to run, not to stop.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-25: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of climate.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix climate.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 21 rows for the file, the title says 21. Held against me trying to read them as true: 826ea8b745 Seven temperature sensors use _MeasuredTemperatureMixin (Indoor, Slab, UpperFloor, LowerFloor, FloorReturn, BufferTank, DHW); MixedHotWaterSensor (litres) also uses it.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-26: refute, low

- Number: 0 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of comfort_band.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix comfort_band.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 28 rows for the file, the title says 28. Overturned as true or only loosely worded: 8cb3234f7e: the docstring tells in the past tense what the two paths did before the rules moved here ('was the only path that checked', 'skipped it'); its present-tense claim, that all three now call one function, holds (services.py:1212,1216). Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-27: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of comfort_floor.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix comfort_floor.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 5 rows for the file, the title says 5. Held against me trying to read them as true: e3b9527971 The bound build reaches only raised_floor (via module-level _comfort_bounds); mark_room_floor is called from the result build at optimizer.py:3996, not the bound build.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-28: verify, low

- Number: 5 of 5 units (finder's harness re-run: 5 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of comfort_learning.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 5, equal to the claim. Perturbation --fix comfort_learning.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 29 rows for the file, the title says 29. Held against me trying to read them as true: 78dec538f6 The value moves once |accumulated evidence| reaches 2.0; one 2 K override at relative_price 1.0 gives 2.0 and moves it at once. No consistency requirement beyond the decayed sum.; 564c859d83 Override evidence is signed: a downward override gives negative evidence and can lower the weight, so the learner is not upward-only.; 6966964a62 Spans at or below 0.25 x band are not returned, so they are recorded as negative evidence; below the fraction a flat profile IS counted as evidence, the reverse of the comment.; and 2 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-29: weaken, low

- Number: 25 of 30 units (finder's harness re-run: 30 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of config_flow.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 30, equal to the claim. Perturbation --fix config_flow.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 293 rows for the file, the title says 293. Held against me trying to read them as true: a6a7cde31b The setup-check confirm step saves options at setup_page.py:197 with _CONFIRM_SCHEMA holding only 'confirm'; that saving page has no after_save field.; 90edbbf1bd Setup places mode/defrost/online/fault pickers in the 'plant' group (1336-1339); the options rows for those keys have no group argument on entities_pump, so the grouping differs. Count of fourteen is correct.; 16d11e2064 Setup-only fields (price_source, Tibber token, weather) take their widget from _SETUP_FIELDS: _prefill_row searches _OPTION_FIELDS then _SETUP_FIELDS, so not every wizard widget is an options-registry row.; and 22 more in evidence.json. Overturned as true or only loosely worded: 762392ec76: names the set the matcher is given; the filter by power shape is the matcher's own; f878825f38: the fourth wrapper also builds a selector from hass, which is what the third kind names; 51a54bee61: resolve runs inside the wrapper, so it does feed the preview; cacc92294e: the named function does what is said of it; only its place in the file is off; 066840e98f: the keys left out are the ones the set beside it names as having no default to post. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 25 of the 30 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-30: weaken, low

- Number: 17 of 18 units (finder's harness re-run: 18 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of const.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 18, equal to the claim. Perturbation --fix const.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 312 rows for the file, the title says 312. Held against me trying to read them as true: 703c02379e Without a lower-floor sensor the lower zone takes the room temperature (4286); no '+ 0.5' floor-return inference found anywhere in the package; floor return only seeds the slab (4276).; 6e6bdd8fe0 Realised cost and energy come from sample.actual_power_kw (7275); the energy counter feeds only the heat-energy meter (857) and attributes, not cost.; 282109dc1d Mode slot CONF_HEAT_PUMP_MODE_ENTITY (147) is written: supply_hold.py:295 guards return_to_heat, which calls pump_mode.write_mode (294). Block lists five slots (147-151), not four.; and 14 more in evidence.json. Overturned as true or only loosely worded: 1bc3a7eb69: both slots are a live entity holding a set-point; one more accepted domain does not change the shape. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 17 of the 18 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-31: weaken, low

- Number: 44 of 52 units (finder's harness re-run: 52 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of coordinator.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 52, equal to the claim. Perturbation --fix coordinator.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 742 rows for the file, the title says 742. Held against me trying to read them as true: 9f7b5b1e43 One definition (499) is the fence, but it has many call sites: 537, 3854, 5208-5213 among others.; 85730cf013 No _replay_step is defined. The function passed is thermal_learning.replay_step (thermal_learning.py:320) via hybrid_source.replay_kwh (coordinator.py:846).; 140b035491 Factory-reset undo points return at 6777 via _async_undo_factory_reset (1154-1171), which rewrites stores without calling _apply_learner_payloads. Not every restore takes that path.; and 41 more in evidence.json. Overturned as true or only loosely worded: f5b5cd5a56: a one-line gist of what the readings are for, not of where the COP state lives; 205a2babb8: one interval plus the worker's reply allowance; the bound a reader plans with is the interval; 3757fb9915: the sentence gives the purpose of publishing the value (so that they can disclose it), and two readers do; 2cb37a7b91: stated in SEK, where the bound is the named constant; the currency scale applies to the same constant; d3c766036f: the same paragraph states the rule exactly: the entry nearest the current time wins; a69f5f8026: three callables observe the coordinator's facts; the fourth reads a Home Assistant calendar; dba7003061: the style named is an early return that leaves no value, which both share; a9129f1894: counts the reads in the closure below, of which there are two. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, readers of cop_residual: also D5-s3-15; name _replay_step: also D5-s3-66; every read goes through InputReader: also D5-s3-10, D5-s3-67. Weakened in count, not in severity: 44 of the 52 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-32: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of curve_learning.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix curve_learning.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 18 rows for the file, the title says 18. Held against me trying to read them as true: 7fd86fae81 Comfort margin is booked each commanded-curve cycle, gated by curve_learning_enabled and commanded (740), and folded by observe (764). No displace condition is applied.; 95df318047 track_comfort floor is base get_temp_bounds (2608), deliberately (thermal_learning.py:751-754). Solve floor is lifted by confidence margins and room lift (4082).. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-33: weaken, low

- Number: 3 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of debugger.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix debugger.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 85 rows for the file, the title says 85. Held against me trying to read them as true: 46504ece34 run_self_tests receives six checks: stores, accuracy, solver, sensors, setup, feeds (950-958).; 410e2dafa6 Bridged failure returns without raising (4507); only unbridged raises (4514). The refresh goes on to solve and publish (3918).; 509fdf195e Windows are the outer loop and variants the inner (713-714): after (week, thinned snapshots) comes (3 days, all snapshots), undoing the thinning.. Overturned as true or only loosely worded: 483f42547d: unavailable and unknown are the state markers the line before admits. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 3 of the 4 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-34: verify, low

- Number: 9 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of defrost.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix defrost.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 58 rows for the file, the title says 58. Held against me trying to read them as true: f5e931663c factor returns f00 whenever f00==f10==f01, ignoring f11 (351-356), so the value jumps at that cell instead of staying continuous.; 1322416a71 Below confidence the lower of trust-blended measured and inferred wins (301-303), so one duty sample can lower the derate.; 86263583e2 _decide is called by factor (350) and summary (599) only. No measured or samples method exists; totals are the properties total_samples and measured_samples (647).; and 6 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-35: weaken, low

- Number: 1 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of device_prefill.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix device_prefill.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 17 rows for the file, the title says 17. Held against me trying to read them as true: fb066ae66b state_class is read by no code: the fuzzy matcher's Named protocol has no state_class (name_match.py:74-107) and config_flow passes None (2302).. Overturned as true or only loosely worded: 5fc8f6a0c9: the longest-key rule is real and the stated outcome holds; 29925386f9: the flow's wrapper returns resolve's empty result unless a name matches, and then there is a form to show. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 1 of the 3 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-36: weaken, low

- Number: 3 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of dhw_charges.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix dhw_charges.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 46 rows for the file, the title says 46. Held against me trying to read them as true: 5356d6d00c optimizer._padded_mask also cuts to n_steps (802) and returns None or the padded mask (804). forced_off_with is not the only fitter.; 6896d9e753 hold_steps returns 0 unless store has attribute 'limited' (539). DhwStore (2150) has no such field, so it returns 0 for every store.; b8af4e0666 wanted = 1 + hold_steps = 1 for DhwStore (544), so one sample at target minus margin passes. No 20-minute hold is checked here.. Overturned as true or only loosely worded: 46d626b5c2: 13 halvings of a run block up to 8.2 kW stay under 1 W, which covers the heat pumps the integration's defaults describe. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 3 of the 4 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-37: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of dhw_draws.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix dhw_draws.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 15 rows for the file, the title says 15. Held against me trying to read them as true: a5f10e5362 max(0.0, x) floors at 0, so -inf becomes 0.0 and only +inf survives (dhw_draws.py:158). Non-finite values are reset at :161; the reset is right, '+-inf kept by max' is wrong for -inf.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-38: weaken, low

- Number: 4 of 5 units (finder's harness re-run: 5 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of dhw_learning.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 5, equal to the claim. Perturbation --fix dhw_learning.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 72 rows for the file, the title says 72. Held against me trying to read them as true: 72576c832c Draw is params.dhw_draw_power (dhw_learning.py:859), from the configured dhw_daily_consumption (thermal_model.py:917), not a learned value. Standby uses midpoint 0.5*(setpoint+dhw_min_temp) (:895), not the setpoint.; 784bce5b2d The shared freeze guard returns REASON_EXTERNAL_HEAT first for every kind incl. TANK_DRAW (learning_freeze.py:213-214), fed by coordinator.py:2585. The guard does cover external heat.; 50d17cda97 Intervals within 2x0.25 h of the charge end return (heated=False, settling=True) (dhw_learning.py:125), so not treated as heated; their usage is deferred in pending (advance, settling branch).; and 1 more in evidence.json. Overturned as true or only loosely worded: c392af796a: the three required callables match the count, and what the learner proposes does land in the shared parameters. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 4 of the 5 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-39: weaken, low

- Number: 14 of 17 units (finder's harness re-run: 17 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of dhw_planner.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 17, equal to the claim. Perturbation --fix dhw_planner.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 128 rows for the file, the title says 128. Held against me trying to read them as true: 5962730042 DhwPlan has 13 fields (dhw_planner.py:199), named unlike the published keys: dhw_windows = plan.windows_text (published_plan.py:206). The method returns (DhwPlan, requirement), not a dict.; ab96107893 lp_max_temp is the LP's ceiling, passed as max_temp= (dhw_planner.py:1074); the LP cannot exceed it. max_temp is itself raised to boost_top at the cycle step (:614), so it is not purely the everyday ceiling.; abb3824adc No _wood_share_vec symbol in the package (grep: only dhw_planner.py:740 docstring and optimizer.py:1076 comment). The helper is valve_store.py:728 wood_share, called at :784.; and 11 more in evidence.json. Overturned as true or only loosely worded: fd01e705be: five call sites lie in alternative paths; that a solve makes more than two was not shown; b2738e5fa7: within the refill window it is the cheapest step with room, which is what the sentence says; 40a35b5686: _beside_at is handed this very array and reads it. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, holiday tier on an hour-only caller: also D5-s3-40. Weakened in count, not in severity: 14 of the 17 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-40: weaken, low

- Number: 6 of 8 units (finder's harness re-run: 8 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of dhw_schedule.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 8, equal to the claim. Perturbation --fix dhw_schedule.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 55 rows for the file, the title says 55. Held against me trying to read them as true: aa5275f35d Normalized output splits wrap windows (_split_wrapping, dhw_schedule.py:495); spec_problem refuses a window under MIN_WINDOW_MINUTES=15 (:722, constant :692), so the split 10-minute piece fails its own loader. A dayless segment before a selected one is dropped (:367).; ef01a07f5f Returns "daily" for seven days (dhw_schedule.py:152-153), never "".; 82825ddf0a Holiday tier is tested before the None-weekday test: with holiday=True and weekday None it returns holiday_windows, not fallback. Fallback only when holiday is false.; and 3 more in evidence.json. Overturned as true or only loosely worded: ca6c78ac6d: the interval notation is for the start; an end of 24.0 is the day's end and nobody reads it wrongly; ce2807de0a: states the general rule; two days read the same as a list or a range. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, holiday tier on an hour-only caller: also D5-s3-39. Weakened in count, not in severity: 6 of the 8 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-41: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of diagnosis.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix diagnosis.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 9 rows for the file, the title says 9. Held against me trying to read them as true: 6749dbc063 Returns None for a non-finite actual_temp before the baseline is simulated, as well as when the baseline raises.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-42: verify, low

- Number: 5 of 5 units (finder's harness re-run: 5 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of diagnostics.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: owner-only
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-43: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of disinfection.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix disinfection.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 41 rows for the file, the title says 41. Held against me trying to read them as true: 82602e17c7 on_attempts is incremented in _claim_on before _write; _write returns False without calling the service when the switch has no usable state, so those count.; 7fb24629cc failed is also set True when the call returns without raising but the switch does not read back the commanded state.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-44: verify, low

- Number: 9 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of draw_range.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix draw_range.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 129 rows for the file, the title says 129. Held against me trying to read them as true: 68822df1cc engaged gates DrawRange.planned, reached only through planned_range, which only diagnostics_view reads; no solve reads it. Solve bottom floor is also absent from the module text.; 554196c981 A non-sweep pass keeps run and is passed to take_pass, which only clears open_kw; run is replaced only by a sweep pass past the gap.; 5309256fbb A whole-minute int beyond int64 reaches np.isfinite(int), which likely raises TypeError; the caller catches only ValueError and OverflowError.; and 6 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-45: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of drift.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix drift.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 39 rows for the file, the title says 39. Held against me trying to read them as true: 5e5be5f6ad Cusum is constructed only in thermal_learning (vent, COP health); the snapshot bias test counts days itself in observe_bias, not via Cusum.; 6bacede6e5 utc_instant reads naive as UTC, but stored_instant reads naive in a caller zone; boost.py passes the HA zone. Not one reading.; 38d3c82ead With naive_zone=None (coordinator.py:398) a naive instant is returned naive, not made aware or dropped.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-46: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of duty_ledger.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix duty_ledger.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 21 rows for the file, the title says 21. Held against me trying to read them as true: 3d57c904bd Unmeasured is the else branch: a metered run of unread kind with the tank unread gives unmeasured, so a meter does not prevent it.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-47: verify, low

- Number: 9 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of duty_switch.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix duty_switch.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 85 rows for the file, the title says 85. Held against me trying to read them as true: c2f5658759 detach, starts_attributes and planner_fields all take coord, not _Record; they use coord only to key _RECORDS or build a default learner.; 0502446976 published() returns dict, planner_pairs() a tuple, split() a LegRule; only mutators such as mode_write return a change flag.; d6365973a8 Only the age arm fails for a stamp ahead; a written leg is returned at :810 with no age check, and short_of at :789 can still keep it.; and 6 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-48: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of early_cutoff.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix early_cutoff.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 41 rows for the file, the title says 41. Held against me trying to read them as true: 5ea2bc9e3f The integration already holds writes under MIN_RUN and MIN_PAUSE (both 10 min, runs.py:39-40) in supply_hold.py:118; early_cutoff reuses them (early_cutoff.py:102).; 61e4972c11 The fault_hold check sets last_held='fault' (:350) before the threshold test (:353), so below-threshold readings also set it.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-49: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of emitter_learning.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix emitter_learning.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 32 rows for the file, the title says 32. Held against me trying to read them as true: 035ba22d94 q_in is the measured _draw_kw (:813) times lr.scales[k]/tot_kw (:465, :460): learned scales reweight the slab split.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-50: verify, low

- Number: 4 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of emitters.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix emitters.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 74 rows for the file, the title says 74. Held against me trying to read them as true: 709df73aae Only battery.py:296 and slab_keep.py:75 call held_slabs; stored_heat_kwh (zone_solver.py:416) loops zone_table/zone_state, not held_slabs.; ad33fe4784 Learned groups use zone_open_parts (:663); groups without a learned multiplier use p.emitter_open_part only (:666), ignoring zone_open_parts.; 53205f5f84 The floor clamps only four named masses (thermal_model.py:282-288); the buffer store returns any mass >= 1e-6 (emitters.py:570), so it can be below 0.1.; and 1 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-51: verify, low

- Number: 4 of 4 units (finder's harness re-run: 4 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of entity.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 4, equal to the claim. Perturbation --fix entity.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 42 rows for the file, the title says 42. Held against me trying to read them as true: 9924bfabcb entity.py imports .payload, .thermal_model, .const, .heat_curve (:28-35); coordinator.py:47 imports .entity.; 8d064064d4 ScheduleStepsSensor returns a bare .get for schedule_steps (sensor.py:1085); dhw_setpoint returns data.get unguarded (entity.py:536).; 40b28950b2 ECL110EffectiveDisplaceSensor reads ecl110_effective_displace with no commanded gate, on ECL110_TOPIC_SLOTS (sensor.py:1463, entity.py:518); state-topic-only installs show it.; and 1 more in evidence.json. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-52: weaken, low

- Number: 4 of 6 units (finder's harness re-run: 6 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of entry_config.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 6, equal to the claim. Perturbation --fix entry_config.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 55 rows for the file, the title says 55. Held against me trying to read them as true: 21cb334ee0 coordinator.py:4202 replaces its _config on a runtime parameter write, with no options save or entry reload.; 877fe44000 dhw_enabled_from_config returns the explicit CONF_DHW_ENABLED flag first (thermal_model.py:1253-1254), then presence.; 9c0b65f79c grid_fee converts a whole float: 60.0 shows '60', an offered option (:129); non-whole values fall back to the default (:130).; and 1 more in evidence.json. Overturned as true or only loosely worded: 557d31c450: upper and lower are the entry's own fixed zones; a name of neither kind does become both; d8fe17d0f2: the two _refused_number fields stand under the next comment, which states their rule; every field under this one is repaired. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 4 of the 6 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-53: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of entry_tasks.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix entry_tasks.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 15 rows for the file, the title says 15. Held against me trying to read them as true: 362ebfb8c6 Several modules call entry.async_create_background_task directly (away.py:252, coordinator.py:2807, others), outside EntryTasks.spawn.; 34fd40393f _kept receives only spawn() tasks; run()'s tick task goes to _stop alone, so _kept omits a running task. end() cancels the union of _stop and _kept.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-54: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of external_heat.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix external_heat.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 67 rows for the file, the title says 67. Held against me trying to read them as true: 6ad47c9692 confirm_samples and release_samples are both 2; the coordinator passes neither, so release needs as many samples as activation.; c25f542e76 suppressing is active or fading; with the wood tank spent (energy <= 0) _decay clears fading at once, so suppression ends before decay_minutes.; a870fd3215 wood_energy_kwh is None only when top or the pump tank temp is missing; with top alone, wood_mean uses top-5 and an energy is computed.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-55: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of fabric_learning.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix fabric_learning.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 46 rows for the file, the title says 46. Held against me trying to read them as true: 7451beaaf3 fold_joint_heat_loss_and_gains calls moments.add, which sets self.last and self.hours on the handed JointGainsMoments; fold_house_heat_loss_step calls fallback callbacks that write coordinator state.; 4dc8189eb4 Joint path returns scale + ALPHA*(target_scale-scale) with target_scale clipped only to 0.3..3.0, so one sample moves scale by up to 10% of it at 0.5, not 1%.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-56: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of fault_hold.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix fault_hold.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 14 rows for the file, the title says 14. Held against me trying to read them as true: 11841c9ccd With no fault entity configured, latch.since is set to None and _move(False) runs, which ends a hold and clears the repair.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-57: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of fault_log.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix fault_log.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 35 rows for the file, the title says 35. Held against me trying to read them as true: be2a6a79e7 Episode rows hold ints plus a text clipped to 161 chars (fault_log.py:121); the ~361 B figure cannot be confirmed from code alone.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-58: weaken, low

- Number: 1 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of fd_gradient.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix fd_gradient.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 14 rows for the file, the title says 14. Held against me trying to read them as true: a00bbbd9d2 The fallback tests (x0+h)-x0 == 0, which does not involve bounds; zero-range bounds get a zero step later at lines 135-137, so they are not the trigger.. Overturned as true or only loosely worded: 9d5e0673e4: 97 is the size of the batch the docstring is describing (96 stepped rows and the base row). Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 1 of the 2 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-59: weaken, low

- Number: 18 of 21 units (finder's harness re-run: 21 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of features_inputs.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 21, equal to the claim. Perturbation --fix features_inputs.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 326 rows for the file, the title says 326. Held against me trying to read them as true: 898098b4da The helper writes raw to disk before the cycle; the null control passes _r12rh_doc, a healthy ring, so that record does hold a room ring.; 43dcf9ea36 Only 'bath' carries every field; 'attic' stores group_id, label, rooms and adjacency; '1-hall_2' stores only group_id and label.; 66dce92166 Loops over two stored documents (duty_switch and room_history) and returns a dict {'duty': 4-tuple, 'room': 4-tuple}, not one tuple.; and 15 more in evidence.json. Overturned as true or only loosely worded: da95486f9e: fc_a is the fixed primary of the fixture, and the entities are what the helper names first; a913c7f1e3: the COP fold runs in the learner the coordinator owns and calls; d84b07beb6: the store's schema does declare the learned keys (store_schema.py:323). Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, 17 freeze callers: also D5-s3-10; floor_return read of ok_value: also D5-s3-10; dead COP sensor and draw tracking: also D5-s3-10. Weakened in count, not in severity: 18 of the 21 units are contradicted; low is already the least severity.
- Reachable: developers only: test labels, printed by the suite, never in Home Assistant
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-60: weaken, low

- Number: 6 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of flow_lift.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix flow_lift.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 58 rows for the file, the title says 58. Held against me trying to read them as true: 6cb666e274 compute_cop takes curve_flow_temp() when flow_curve_cop is on; that flag defaults False (const.py:1013). At default config a direct plant gets no flow term, as stated.; e9ac36e945 Samples are stored clipped and phi() takes their median, matching the gloss. The identity fails for even windows: [-1,-1,-1,.5,.5,.5] gives 0 vs 0.25.; fe6d845f68 Alpha 0.1 per admitted interval: time constant about 10 intervals, about 5 h at the 30 min default (const.py:1837). Admission is gated, so it is slower, but nothing here makes it weeks.; and 3 more in evidence.json. Overturned as true or only loosely worded: 20a388c4a5: names the two readings the bias fold compares; the others serve other folds; 843c964286: names the two readings the bias fold compares; the others serve other folds; fe33861d76: 96 samples are a day of 15-minute cycles: a conversion, not a claim on the default interval. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 6 of the 9 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-61: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of flow_meter.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix flow_meter.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 22 rows for the file, the title says 22. Held against me trying to read them as true: 78fb398dab With sees_dhw True, any running duty returns RUN_METERED, including duty None. Unknown-duty None applies only when sees_dhw is False.; 0a58f64fe1 replay_freeze is also called by the solar-aperture fold (thermal_learning.py:1288), a third user; the split gate (thermal_learning.py:1527) applies it per zone group. 'The two learners' omits them.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-62: refute, low

- Number: 0 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of freq_control.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix freq_control.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 36 rows for the file, the title says 36. Overturned as true or only loosely worded: a7dff5a18b: executed: with a sound lowest bucket (0.05 kW/Hz) and a phantom top bucket (2 kW/Hz) on a 20-120 Hz range, a 3 kW target is answered at 25.7 Hz, 0.7 Hz above the lowest mid (25.0), where the sound slope needs 60 Hz; the phantom does pull every target to the range's floor, as the comment says. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-63: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of grid_fee.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix grid_fee.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 33 rows for the file, the title says 33. Held against me trying to read them as true: 0da473f6ca Returns the minimum: starts at fixed, replaced by any smaller rule rate, positive or not (grid_fee.py:436-440). Fixed 0.5 with rule 0.1 returns (0.1, 'rules').; e4bcf19e5b Parse failure empties only rules; fixed is read before parsing and returned, so the fixed fee still applies. 'Zero fees' overstates; the log line says no ToU fees.; 02a72cd7a4 The ceiling is SEK-sized and scaled per currency: HUF x50 gives 500 HUF/kWh. The code does not keep 10 as one ceiling in every currency, against 'in every currency'.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-64: verify, low

- Number: 3 of 3 units (finder's harness re-run: 3 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of heat_curve.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 3, equal to the claim. Perturbation --fix heat_curve.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 63 rows for the file, the title says 63. Held against me trying to read them as true: 710ad015ac Write-cap refusal returns False (heat_curve.py:469-471) without setting send_failed. Displace discards the writer's return (:373), so sent keeps its MQTT-arm value and True is returned (:377).; 0f5d89160c Entity path records its write before the send (heat_curve.py:673). A restore is recorded only after its write landed (off_restore.py:567 restored, then heat_curve.py:182), so not ahead of it.; 5c1c6f9cb0 send_failed is set only on arm refusal, unread entity, raised call or step ending (474). The W4 guard (469-471) and day budget (660-666) return False without setting it.. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-65: weaken, low

- Number: 3 of 6 units (finder's harness re-run: 6 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of heat_energy.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 6, equal to the claim. Perturbation --fix heat_energy.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 100 rows for the file, the title says 100. Held against me trying to read them as true: 7314da5d1d observed_duty returns the actual-duty role's served first whenever it is read (270-271), fed by observe_mode (548). Such intervals are observed then; the mode-only rule applies only when served is unread.; 57d53c3d13 ModeDwell takes whatever change time its caller passes. observe_mode passes served_since when the duty role read (528), else the mode entity's last_changed.; 520aa2b7bb An unobserved step sets the open span's hot-water total to None (719). span_heat then gives rest None and space_kw None (443-444); no charge is subtracted.. Overturned as true or only loosely worded: 55aba7d361: the None it names is real; the docstring does not say there is no other; a4b064430f: its working claim, that no learner is reached, holds in every case that returns it; d2cbe66fed: the first replay of a measured heat is what earns the basis; whether that replay folds is a nuance. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault. Weakened in count, not in severity: 3 of the 6 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-66: verify, low

- Number: 1 of 1 units (finder's harness re-run: 1 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of hybrid_source.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 1, equal to the claim. Perturbation --fix hybrid_source.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 38 rows for the file, the title says 38. Held against me trying to read them as true: 1b6e14e68c No _replay_step exists; coordinator.py:846 passes thermal_learning.replay_step. args[4] is dt_h (thermal_learning.py:326), the hours, as stated.. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, name _replay_step: also D5-s3-31.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-67: weaken, low

- Number: 8 of 9 units (finder's harness re-run: 9 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of inputs.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 9, equal to the claim. Perturbation --fix inputs.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 129 rows for the file, the title says 129. Held against me trying to read them as true: 7d3bb32401 Price entity state is read directly via hass.states.get (coordinator.py:2476), the weather entity too (4614), and the scenario price entity (scenario_offer.py:380). None of these goes through InputReader.; 1724c0a360 None routes to age_limit_for (1256). A source never seen re-reporting takes INPUT_ON_CHANGE_MAX_AGE_MINUTES (380), which is inf for power and mode (const.py:2063), not INPUT_MAX_AGE_MINUTES.; 1a2f87994a record=False skips health.record (1251). read_room (1491) and the list read (1535) pass record=False, so those reads never enter InputHealth. record_secondary records only the first failing PV forecast entity (1565).; and 5 more in evidence.json. Overturned as true or only loosely worded: fed6be0221: states whom the public helper is for; nothing in the code says otherwise. Consequence: no behaviour changes; a developer who trusts the text is misled. Same fault elsewhere, every read goes through InputReader: also D5-s3-10, D5-s3-31. Weakened in count, not in severity: 8 of the 9 units are contradicted; low is already the least severity.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-68: verify, low

- Number: 2 of 2 units (finder's harness re-run: 2 units; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment units of issues.py whose disputed words stand in the file beside live code lines that contradict them on the verifier's own reading
- Method: V1: c1_false.py over all files and --fix per file; V2: v2_count.py (own tokenizer pass, deciding code lines chosen apart from the finder's checks) with --blank to 0, v2_probes.py where behaviour decides; V3: seam rule run on a tree with a planted false comment
- Attacks: Re-run as the header says: 2, equal to the claim. Perturbation --fix issues.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 19 rows for the file, the title says 19. Held against me trying to read them as true: 43d6593601 _clear_worker_fallback deletes its repair directly via ir.async_delete_issue (coordinator.py:1623), using the issue_registry import (319), not the issues.py writer.; 54de7890c8 set_issue is called without persistent=True (209; default False at 67), so the notice is not persistent. release() clears non-persistent issues on unload (158-159).. Consequence: no behaviour changes; a developer who trusts the text is misled. No other finding of the unit holds the same fault.
- Reachable: yes: the text sits in shipped production code; it is read by developers, never run
- Class: I5 (documentation drift, contradicting the code); seam rule enumerates: no: it re-evaluates a fixed list of recorded units; a false comment planted in battery.py left its count at 2

## D5-s3-69: verify, low

- Number: 3 units (finder's harness re-run: 3 units; --plant 4; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: .md names in comments and docstrings of the package that no file of the tree bears
- Method: V1: mech.py and --plant; V2: v2_small.py (tokenize and ast over the whole package)
- Attacks: Re-run: 3; --plant: 4. Mine: 3 (accuracy.py twice BLOCKED.md, const.py once BODY.md). Looked for the files anywhere in the tree: none. No behaviour changes; a developer cannot follow the reference. The same files carry other findings (D5-s3-15, D5-s3-30) on other units.
- Reachable: yes: shipped production comments, read by developers only
- Class: I5 (documentation drift), dead citation; seam rule enumerates: yes: it re-reads every comment unit of the cells and rose to 4 on a planted one

## D5-s3-70: verify, low

- Number: 1 unit (finder's harness re-run: 1 unit; --plant 2; load1 1.91, thread_factor 1.00 (a count; neither moves it))
- Metric: comment blocks of the package that say only in which version something came
- Method: V1: c3c4.py and --plant; V2: v2_small.py (own block join and pattern over the whole package)
- Attacks: Re-run: 1; --plant: 2. Mine: 1 (config_flow.py:188). Its only sentence is history and deleting it loses no reason, so C4 fails it; no other reading is open. No behaviour changes. The file carries D5-s3-29 on other units.
- Reachable: yes: a shipped production comment, read by developers only
- Class: N-comment-style, criterion C4 in place of C5; seam rule enumerates: partly: it finds the bare version form, not history told in other words (its 42 c4 candidates are left to reading)

## Ledger sample, seat D5-s3

30 rows marked `true` were drawn from each ledger with `random.Random(13).sample` over its `true` rows in file order. Each was checked against the code it describes.

- `ledger_m3.tsv` (strings): **1 of 30** false or unsupported (0 false, 1 unsupported).
- `ledger_m4.tsv` (comments): **4 of 30** false or unsupported (2 false, 2 unsupported).
- Together: **5 of 60**. The sentences below are leads, not findings.

| ledger | row | line | outcome |
|---|---|---|---|
| m3 | `entry_config.py#bcbbac1cdb` | 595 | holds |
| m3 | `fabric_learning.py#efe004fb43` | 594 | holds |
| m3 | `features_inputs.py#10d3562f01` | 6704 | holds |
| m3 | `features_inputs.py#bebcdeb69e` | 6700 | holds |
| m3 | `features_inputs.py#ebc6367bd4.1` | 673 | holds |
| m3 | `features_inputs.py#97c6c78eeb.1` | 2260 | holds |
| m3 | `features_inputs.py#71ddec5f7a.2` | 688 | holds |
| m3 | `coordinator.py#7ceb0f6b9e.1` | 5208 | holds |
| m3 | `features_inputs.py#f7843297ed` | 6381 | holds |
| m3 | `drift.py#5172362d05` | 386 | holds |
| m3 | `features_inputs.py#0bb00e3302` | 6564 | holds |
| m3 | `coordinator.py#7034f0e3c0` | 6309 | holds |
| m3 | `features_inputs.py#a98a238534.1` | 5562 | holds |
| m3 | `diagnostics.py#be9d3625f8` | 409 | holds |
| m3 | `features_inputs.py#37ca50b0b9` | 6163 | unsupported: "the learner starts from nothing" is asserted nowhere: the check compares loads, warnings, the loaded flag and the untouched file |
| m3 | `features_inputs.py#3608a6c33e` | 5370 | holds |
| m3 | `coordinator.py#4eb14320b8` | 5210 | holds |
| m3 | `coordinator.py#8588ff0bec` | 3264 | holds |
| m3 | `comfort_band.py#7a1acc33fb` | 154 | holds |
| m3 | `features_inputs.py#2ee2008ae2` | 3529 | holds |
| m3 | `features_inputs.py#775b53b81d.2` | 2258 | holds |
| m3 | `dhw_schedule.py#3bd3c8b99b` | 178 | holds |
| m3 | `features_inputs.py#dd9f8d887a.1` | 260 | holds |
| m3 | `frontend.py#e2ae39b3b5` | 71 | holds |
| m3 | `assistant.py#5438513a61` | 625 | holds |
| m3 | `features_inputs.py#ecc2a888d9` | 961 | holds |
| m3 | `coordinator.py#ffbf3b42d2` | 1572 | holds |
| m3 | `features_inputs.py#a5c07ac530.1` | 2236 | holds |
| m3 | `features_inputs.py#feea84c57b` | 5570 | holds |
| m3 | `assistant.py#63eb2ef7fa` | 627 | holds |
| m4 | `coordinator.py#2bab5894ff` | 1276 | holds |
| m4 | `coordinator.py#b8d1a55d9d` | 4290 | holds |
| m4 | `batchmath.py#6cfdb41a47` | 23 | holds |
| m4 | `assistant_flow.py#d4d166f082` | 154 | holds |
| m4 | `dhw_draws.py#bf10fbdbdc` | 176 | holds |
| m4 | `fd_gradient.py#8e3ab0aa01` | 25 | holds |
| m4 | `disinfection.py#4e36f43581` | 158 | false: "failed tells the two apart": it is cleared only by a good write, so a refusal after a failed write still reads failed (miss_probe.py: refused, failed still True); diagnostics publish it as write_failed |
| m4 | `climate.py#b93151e468` | 1 | holds |
| m4 | `coordinator.py#cdc15b4808` | 886 | holds |
| m4 | `entry_tasks.py#e2d188191d` | 19 | holds |
| m4 | `coordinator.py#8df6e5e3fa` | 5323 | holds |
| m4 | `heat_curve.py#4a444dd897` | 608 | holds |
| m4 | `const.py#0b6dde97c4` | 1178 | holds |
| m4 | `assistant.py#249c67c2c4` | 259 | false: "built purely from existing predicates": the solar_pv gate is a new lambda in this function (assistant.py:265) |
| m4 | `coordinator.py#7066f6c5a8` | 4713 | holds |
| m4 | `fault_log.py#08254050a6` | 259 | holds |
| m4 | `__init__.py#6698c01b15` | 348 | holds |
| m4 | `coordinator.py#21c9830dd2` | 1017 | holds |
| m4 | `const.py#d81301e4fa` | 652 | holds |
| m4 | `config_flow.py#f668a03034` | 2389 | holds |
| m4 | `fuse_advisor.py#866e0ba257` | 87 | holds |
| m4 | `away.py#00bfc356bc` | 251 | holds |
| m4 | `coordinator.py#67ad147386` | 3342 | holds |
| m4 | `comfort_floor.py#7a15e57b48` | 43 | unsupported: "makes the solve infeasible": comfort is a priced term, not a constraint of the solve; nothing in the code makes it infeasible |
| m4 | `coordinator.py#7fb9775633` | 4427 | holds |
| m4 | `boost.py#7e7c1f5aa3` | 564 | holds |
| m4 | `inputs.py#590169845c` | 1624 | holds |
| m4 | `const.py#7bd691b2b6` | 521 | holds |
| m4 | `away.py#6466c99d2f` | 371 | holds |
| m4 | `batchmath.py#02e09141eb` | 1 | unsupported: "re-planned 19 of 51 stress scenarios on CI's x86_64" is a past measurement that nothing in the tree settles; the rest holds |
