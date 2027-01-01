# verify-D6-5

Harnesses: `v_f123.py` (D6-s11-01, -02, -03), `v_f4.py` (D6-s11-04); each header says how to run it. All numbers are counts; the finder's harness ran twice side by side (load1 1.68).

## D6-s11-01: weaken, low

- **value**: light 548/548 advices, skip 202/326 advices contradicted (2 of 2 reason texts)
- **metric_definition**: distinct reason texts, and the share of advices published by build_wood_fuel_view through WoodBurnAdvisorSensor whose reason is contradicted by the prices: light = advised hour dearer than the mean night hour offered; skip = next day's mean price not above the rest of today's
- **method**: V1: probes.py re-run as its header says: wood_contradicted=2, --perturb 0. V2: v_f123.py f1, 200 seeded 35-hour price days x 3 wood prices, real birch price, production view and sensor; --perturb (selection inverted) gives 0/600 and 0/282.
- **attacks**: What does the house do wrong: nothing. The advised action and hour follow the code's rule (light where pump heat is dearest against wood, skip when a later hour is cheaper than wood); only the explanation is wrong. What stops it: WoodBurnAdvisorSensor is diagnostic and disabled by default, needs a priced wood furnace and a wood tank probe, and the card reads the entity, not its reason attribute; no notification carries it. Hence low, not medium. Leave-one-out over the wood price: light 200/200, 188/188, 160/160; skip 26/29, 71/105, 105/192, so no cell carries the result. Partial survival: the skip text is true in 124/326 advices, when the next day is dear on average but holds one hour cheaper than wood; the finder's 'next day cheaper' is the common case, not every case. Null control, flat price: light is still advised, still called a cheap night, though no hour is cheaper. tests check action only, not reason.
- **reproduced**: 2 (perturbed 0); load1 1.68, thread_factor 0.976; a count
- **independent_value**: 548/548 light, 202/326 skip (perturbed 0/600, 0/282)
- **reachable**: yes: pure code behind coordinator data['wood_fuel'] and a real sensor attribute, no stub-only symbol; only on installs that enable the sensor and price their wood
- **class**: I5
- **seam_rule_enumerates**: yes: lines 340 and 348 are both reason texts (312 is the empty one)

## D6-s11-02: verify, low

- **value**: 2 of 6 lifetime accumulator sensors (TotalEnergySensor, TotalCostSensor)
- **metric_definition**: concrete _AccumulatingSensor subclasses whose period text names this_month_kwh/this_month_cost while the month ledger has figures and the sensor publishes neither
- **method**: V1: probes.py sensor_contradicted=1, --perturb 0. V2: v_f123.py f2 walks the subclasses on a real coordinator: 2/6, --perturb 0/6. Second independent source: the recorded payloads in tests/golden/coord_*.json, all 6 topologies: total_energy and total_cost carry the text and no month attribute, 12/12; the other four sensors publish it, 24/24.
- **attacks**: A missing ledger could explain the absence: excluded, the space and hot water sensors publish the month in the same payload. A subclass override: none. Consequence: a user following the text looks for an attribute that is not there; no state, statistic or control is affected, and the month can be had by adding the two split sensors. Low stands. The finder's value 1 counts the sentence, mine the sensors.
- **reproduced**: 1 sentence, 2 sensors (perturbed 0); load1 1.68, thread_factor 0.976; a count
- **independent_value**: 2/6 sensors; golden payloads 12/12 (perturbed 0/6)
- **reachable**: yes: both sensors are created on every install; period is a published attribute (not recorded)
- **class**: I5
- **seam_rule_enumerates**: partly: the grep lists the classes that set _ledger_line; the two faulty classes are found only by their absence from it

## D6-s11-03: verify, low

- **value**: 2 of 2 later-read paths lift the block without a restart
- **metric_definition**: paths (same store object read again; new store object, as an entry reload builds) on which, after a failed read, one later successful read in the same process lets a save reach the file
- **method**: V1: probes.py store_contradicted=1, --perturb 0. V2: v_f123.py f3: the first save is refused, then after one good read the next save lands, on both paths; --perturb (reads keep failing) 0/2.
- **attacks**: Is a second read reachable without a restart: yes, the coordinator builds its stores in __init__, so an entry reload reads again, and the modules that build a store per call read again on use. The text errs on the safe side: it names a stronger step than needed and no data is lost by following it; a restart does lift the block. async_replace also lifts it. Log text only, no repair issue. The stub's Store is an in-memory one (tests/ha_contract.py), but the deciding code is the production override, and only its base read and write were replaced. Resembles D6-s11-12 by the finder's note; joining is the judge's.
- **reproduced**: 1 (perturbed 0); load1 1.68, thread_factor 0.976; a count
- **independent_value**: 2/2 paths (perturbed 0/2)
- **reachable**: yes: any read error other than a version mismatch, followed by a reload of the entry
- **class**: I5
- **seam_rule_enumerates**: yes: it lists every set (411, 414), clear (394, 408, 532) and use of the block; the sentence itself is in _unread_text, lines 89-91

## D6-s11-04: weaken, low

- **value**: 22 distinct claims, not 26; 19 firm, 3 debatable
- **metric_definition**: distinct claims of nb.json (one per probe, however many keys repeat it) that production contradicts on an input an install can have, a claim with a fair true reading counted apart
- **method**: V1: probes.py nb_contradicted=26, --perturb 0. V2: v_f4.py drives all 22 claims with my own inputs, several per claim: 19 firm + 3 debatable contradicted, 0 errors; --perturb 0 + 0. The 36 false nb.json rows of LEDGER.tsv were counted directly.
- **attacks**: The number: 26 adds len(where) per probe, so four probes (combi credit, review step, overdue cycle, radiator share) count twice, against the finding's own 'one probe per claim'. 22 probes; 25 distinct texts among the 36 false rows, since the overdue sentence is word for word the same under both keys. Debatable: refused_unmodelled while manual (the 'while' clause can state when the mode would be modelled), wood settings at quick setup (the page does record the wood tank probe, not type, packing, price or efficiency), element use means late heating (a motivating sentence). Level-dependent: radiator share 0 and 1 hold on a two-zone install without both emitter answers; the heavy-floor sentence holds with floor heating; export beats surplus heating only where compensation exceeds the import price, which I reproduced at a 0.4 noon price (7.49 kWh at 0.4, 4.00 at 1.0). Leave-one-out: dropping any probe leaves 21 claims. Worst for a household: two claims about the anti-legionella cycle (refused writes stop after 2 tries; an off-step cycle waits a whole interval, 7 days by default, not a day); the notices themselves are raised, so the user is told to act. Nothing is controlled by a text. Low stands. Resembles D6-s11-14 by the finder's note.
- **reproduced**: 26 label entries from 22 probes (perturbed 0); load1 1.68, thread_factor 0.976; a count
- **independent_value**: 19 firm + 3 debatable = 22 claims (perturbed 0)
- **reachable**: yes: the deciding functions are production code on form-reachable settings. homeassistant is not installed in this box, so the forms were not rendered; c11 and c20 ran on stand-in hass objects, and neither outcome rests on executor or loop behaviour
- **class**: I5
- **seam_rule_enumerates**: no: it lists the false rows of this seat's ledger for nb.json only (36 rows); the same sentences in en.json, strings.json and the other languages are not listed. The command needs a git checkout, which this tree is not, so its rows were read from LEDGER.tsv

## Ledger sample, seat D6-s11

30 of the 3793 rows with verdict `true`, `random.Random(13).sample` over file order. **Miss rate: 1 of 30 false (row 26); 1 of 30 not checkable here (row 17).** Labels were checked against their key and English text, sentences against the code.

Lead (not a finding): `solve_pipeline.py:124`, 'Running heat pump optimization (predictive MPC)', is logged also when no optimization starts. The seat's own ledger row states this and still says `true`.

| n | unit | sentence | check |
|---|---|---|---|
| 1 | nb.json#b53bf7cde3 | Returtemperatur er for en regulator som tar settpunktet som sitt mål for returvann (en Luxtronik gjennom Smart Home Interface, for eksempel, antas å være en slik); den skrives som et turvannssettpunkt, med den vurderte holdingen, værkurven og 25 °C-grensen flyttet 5 K ned til returverdier. | holds |
| 2 | nb.json#7d82839977 | Hvor langt under den mugg-trygge grensen det målte rommet kan falle før den binære sensoren Gulvgrense for mugg brutt slår seg på. | holds |
| 3 | nb.json#2240db18fb | Den lærte modellen ble gjenopprettet fra et øyeblikksbilde | holds |
| 4 | nb.json#c23ad29232.12 | Konfigurasjonsoppføring | holds |
| 5 | nb.json#c9c0e3bbfe | Den lærte modellen driver | holds |
| 6 | nb.json#f59c959c52 | Plan: besparelse i prosent | holds |
| 7 | nb.json#014f124ddb | Varm tanken jevnlig opp til desinfeksjonstemperaturen. | holds |
| 8 | nb.json#4cca861484.1 | Skrives inn i konfigurasjonen, så den overlever en omlasting. | holds |
| 9 | nb.json#7fce15611d | Assistentens JSON-svar | holds |
| 10 | nb.json#09d79e8acc.1 | Turtemperatur | holds |
| 11 | nb.json#903b2ba90d | Systemoversikt og oppsett | holds |
| 12 | nb.json#5e922e6ada | luften rundt tanken kan være varm eller like kald som ute | holds |
| 13 | nb.json#0e3747f63a | Uten en Feiltekst-entitet lagres hver feils start og slutt for Last ned diagnostikk, med kode for en numerisk måling i hex. | holds |
| 14 | nb.json#4689c1f471.1 | Andelen av typeskiltets elektriske effekt varmepumpen beholder innenfor et stille tidsrom, 0,6 til 1,0 (en lavere verdi avvises); et målt tak for stille modus, der pumpen oppgir ett, tar dens plass. | holds |
| 15 | nb.json#aa93566fdb | Feil ved oppdatering av data; teknisk detalj: {error} | holds |
| 16 | nb.json#2c4199d40d | Satt for hånd | holds |
| 17 | nb.json#b9fb97dd84.4 | Frem til versjon 5.1.7 gikk temperaturglidebryteren på termostatkortet én grad forbi den varmeste akseptable temperaturen og lagret det den fikk, så ett enkelt trykk på øverste hakk kunne lagre et mål over taket. | NOT CHECKABLE: rests on two release tags; the tree carries no history |
| 18 | nb.json#f7c60a7d9e | AI Task-entitet | holds |
| 19 | nb.json#0b55da1d68 | Ekstra varmetap mens det regner. | holds |
| 20 | thermal_learning.py#9f2e42feb8 | Could not load %s: %s | holds |
| 21 | nb.json#2ef9d0fa3a | Tilbakekobling fra anlegget | holds |
| 22 | nb.json#72c585eb9d | Nedkjølingsrate for buffertanken | holds |
| 23 | nb.json#50a451dae6 | En komforttemperatur om dagen på {value} °C ligger utenfor komfortbåndet på {minimum}-{maximum} °C. | holds |
| 24 | nb.json#dab607684e.1 | Varmepumpen blir stående i kjøling etter at optimalisereren skrev en varmemodus | holds |
| 25 | nb.json#ac8a292846.1 | Tidene varmtvann må være tilgjengelig, f.eks. | holds |
| 26 | solve_pipeline.py#229e1df791 | Running heat pump optimization (predictive MPC) | FALSE: logged before begin_solve; with a run already in flight no optimization starts (solve_pipeline.py:124-127) |
| 27 | nb.json#9a77891f2b.3 | Brukes bare for et hus med to soner, der det bestemmer varmelageret i øvre etasje og hvordan varmen avgis. | holds |
| 28 | nb.json#78caa5ef6e | Hvor raskt tanken kjøles ned når ingen bruker varmtvann, målt ved 45 °C i et rom på 20 °C. | holds |
| 29 | nb.json#52e06f4993 | Lavere verdier betyr bedre isolasjon. | holds |
| 30 | nb.json#2998697b77 | Optimalisererens prediksjoner har vært jevnt feil i flere dager, noe som vanligvis betyr at noe ved huset eller systemet endret seg raskere enn lærerne kan følge. | holds |
