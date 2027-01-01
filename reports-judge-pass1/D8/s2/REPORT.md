# D8-s2, round 13: names, ids and translations (D8.M3)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 1 finding, 8 non-findings, nothing unfinished. Exposure: none.

## Method

`m3_names.py` takes every line of `python3 tools/audit/enumerate.py d8-cells` (1152: entity by state by language). It builds all 92 declared entities through each platform's real `async_setup_entry` on three houses: a plain one, one with every input slot filled, and one with rooms, two floor-heated zones, the duty option and a second heat source. It then checks labels, names, ids, states and families. Names are sorted by ICU (`Intl.Collator` in Node), as the browser does, not by the suite's hand-written table. All 192 labels were also read side by side in the six languages.

`m3_terms.py` counts the words each catalogue uses for the lower and the upper floor.

The first run showed 54 split families. That was a harness error: the test stub's base class sets `_attr_name = None`, so every entity took the device's name. Counting only the integration's own classes gives 0.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D8.M3 | 1152 | 1152 | none |

C1 (carried over from round 12): examined, as part of the full set.

## Finding

### D8-s2-01 (low, hygiene): A temperature or power limit is published as the building's floor or roof in sv, nb, da, de and fi

Of the 35 catalogue cells (7 labels, 5 languages) whose English text uses floor or ceiling for a temperature or power limit, 25 name the building's floor or roof instead of a limit.

The English metaphors 'floor', 'ceiling' and 'coasting' were translated word by word. Swedish 'Lyfter golvet för ett rum' and Finnish 'Nostetaan lattiaa' read as raising the physical floor, in an integration that also reports a real heated floor; 'takprovet', 'taksonden', 'loftsonden' and 'kattokoettimella' read as a probe in the roof. Swedish 'i medgång' for coasting means 'in good times'. The same catalogues word a limit as a limit in neighbouring labels (comfort_floor, later_floor).

- Command: `PYTHONPATH=tests/hastub:tests:custom_components $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D8/s2/m3_names.py`
- Result: `limit_as_building_part=25` of `limit_cells=35`. By language: sv 7, nb 7, da 5, fi 5, de 1.
- Perturbation: `--perturb words` gives 0.
- Null control: two neighbouring limit labels give 0 of 10, and a name that means the real floor gives 5 of 5.
- Limit of the number: the 7 labels were chosen by reading the English text. "Golv" and "tak" can also mean a limit in Swedish and Norwegian, so those cells are ambiguous rather than plainly wrong; the Finnish, Danish and "i medgång" wording is the strongest part.
- Fix: reword the labels. No key, id or code changes.

Cells:

- sv sensor.plan_narrative state=idle_coasting: Över golvet, i medgång
- nb sensor.plan_narrative state=idle_coasting: Over gulvet, glir
- sv sensor.plan_narrative state=room_floor: Lyfter golvet för ett rum under sin måltemperatur
- nb sensor.plan_narrative state=room_floor: Løfter gulvet for et rom under målet
- da sensor.plan_narrative state=room_floor: Hæver gulvet, fordi et rum er under sit mål
- fi sensor.plan_narrative state=room_floor: Nostetaan lattiaa tavoitteensa alapuolella olevan huoneen vuoksi
- sv binary_sensor.mold_floor_breach name: Mögelgolv underskridet
- nb binary_sensor.mold_floor_breach name: Gulvgrense for mugg brutt
- de binary_sensor.mold_floor_breach name: Schimmel-Bodengrenze unterschritten
- sv sensor.learning_model_status attr=pump_max_power_source:state=ceiling_probe: Uppmätt av takprovet
- nb sensor.learning_model_status attr=pump_max_power_source:state=ceiling_probe: Målt av taksonden
- da sensor.learning_model_status attr=pump_max_power_source:state=ceiling_probe: Målt af loftsonden
- fi sensor.learning_model_status attr=pump_max_power_source:state=ceiling_probe: Mitattu kattokoettimella
- sv sensor.learning_model_status attr=pump_max_power_reason:state=awaiting_probe: Inställd: takprovet har ännu för få mätpunkter
- nb sensor.learning_model_status attr=pump_max_power_reason:state=awaiting_probe: Konfigurert: taksonden har for få prøver ennå
- da sensor.learning_model_status attr=pump_max_power_reason:state=awaiting_probe: Konfigureret: loftsonden har endnu for få prøver
- fi sensor.learning_model_status attr=pump_max_power_reason:state=awaiting_probe: Määritetty: kattokoettimella on vielä liian vähän näytteitä
- sv sensor.learning_model_status attr=pump_max_power_reason:state=contradicted: Inställd: takprovets mätpunkter går isär, så husets last begränsade några
- nb sensor.learning_model_status attr=pump_max_power_reason:state=contradicted: Konfigurert: taksondens prøver spriker, så husets last begrenset noen
- da sensor.learning_model_status attr=pump_max_power_reason:state=contradicted: Konfigureret: loftsondens prøver er uenige, så husets last begrænsede nogle
- fi sensor.learning_model_status attr=pump_max_power_reason:state=contradicted: Määritetty: kattokoettimen näytteet ovat ristiriidassa, joten talon kuorma rajoitti osaa
- sv sensor.learning_model_status attr=pump_max_power_reason:state=lapsed: Inställd: takprovets mätning är för gammal
- nb sensor.learning_model_status attr=pump_max_power_reason:state=lapsed: Konfigurert: taksondens måling er for gammel
- da sensor.learning_model_status attr=pump_max_power_reason:state=lapsed: Konfigureret: loftsondens måling er for gammel
- fi sensor.learning_model_status attr=pump_max_power_reason:state=lapsed: Määritetty: kattokoettimen mittaus on liian vanha

## Non-findings

| what held | number |
|---|---|
| Every declared family of names is one run in the six languages, sorted by ICU, the browser's own collation, over the names Home Assistant shows | name_family_split=0 (1 under --perturb split) |
| Every declared family is one run in each platform's suggested entity-id sort, over the 92 entities the real async_setup_entry builds | id_family_split=0 (1 under --perturb id); entities_built=92 of 92 |
| Every catalogue cell has a non-blank, unpadded label wherever strings.json gives one, and en.json equals strings.json | missing_label=0, padded_label=0, en_differs_from_strings=0 over 1152 cells (missing 1 under --perturb drop) |
| No two entities show the same name in one language, and no two states of one entity share a label | duplicate_name=0 (1 under --perturb dup), duplicate_state_label=0 |
| One state code with one English label has one label in every language | one_state_two_words=0 |
| Every sensor with a fixed list of states labels exactly those states, and every labelled attribute code exists as a string in the module that produces it | options_vs_labels=0, attr_label_without_code=0 |
| Text left identical to English is only the preset 'Auto' in da, de, fi and nb, the ordinary word in each | same_as_english=4 |
| The lower and upper floor temperature sensors use the storey word their catalogue uses most | entity_term_minority=0 of 10 (8 under --perturb) |

Commands: `m3_names.py` for all but the last row, `m3_terms.py` for that one.

## Leads

- `custom_components/heatpump_optimizer/translations/de.json` (config/options texts naming the lower floor): The German settings call one storey Untergeschoss (usually a basement), untere Etage and Erdgeschoss; sv, nb and da also mix two or more words (m3_terms.py: 8 of 10 language and storey pairs).
- `custom_components/heatpump_optimizer/narrative.py` (TEMPLATES): The narrative sentences for room_floor and idle_coasting carry the same literal floor wording (sv golvet and 'i medgång', nb/da gulvet, fi lattian nosto), so a fix of D8-s2-01 should cover them.
- `custom_components/heatpump_optimizer/translations/` (exceptions.system_identification_not_armed_*, issues.comfort_band_contradiction*): The ceiling probe and the comfort band's top are worded as a roof in nb, da and fi, and partly in sv.

## Harnesses

- `m3_names.py`: perturbations `split`, `id`, `drop`, `dup`, `words`; `--table` prints every label and sort.
- `m3_terms.py`: `--perturb`.

Both finish in seconds; every number is a count, so none is provisional.
