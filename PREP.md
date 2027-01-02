# R13-NZONE-FORM and R13-NZONE-BARE-FORM: build sheet

Read at main 33fe6194ce, plan/r13 c789cdac7b, roster 9a6fa3a5d8, design/r13-per-room-r5 50a1936267, design/r13-nzone-bare-valves 5c1eea0a68,
r13-settings-table-wip 76ab98b615, r13-nzone-publish-wip 92b07e15ad, r13-card-house-wip 76c4a1b833.
Everything here is READ in the code or quoted. RUN: the patch of appendix A on r13-settings-table-wip with the checks of appendix B. Without it 1, 2, 4, 5, 6, 8 and 9 fail, 3 and 7 pass; with it all nine pass, and the 13 zone-editor checks of tests/features_surface.py that stand before the two-zone question pass too. Check 8 with a real throttling valve: PASS. NOT run: the rest of that file, any other script, the rule in setting_rules.py, the strings, the card.
In the code below the spaces around a double equals sign are left out on purpose; put them back.

## 0. State
- The roster gives both groups an empty findings list and an empty carry list. They are features: this sheet is what to build, not what to repair.
- No builder branch on origin at 01:27Z for either group or for R13-NZONE-ACTUATION.
- One carry reaches BARE-FORM from the review of the bare-valve design: rbv-test-moment (section 7).

## 1. What waits for what
| part | waits for | why |
|---|---|---|
| zone_answers.py, zone_flow.py, the strings, their tests | R13-SETTINGS-TABLE only | there form() goes through _zone_form, setting_rules is the one judge, and the assistant with suggested_answers and save_suggested is gone |
| the rule when a room may be driven (E2, E6, E8) and the sum of shares (C9) | R13-NZONE-ACTUATION | one owner: room_actuation.py. The form asks it, and copies nothing |
| the key control in a zone row | R13-NZONE-PUBLISH, then R13-NZONE-ACTUATION | ZoneView and rooms.zones_published arrive with the first, the states with the second |
| the card row | R13-CARD-HOUSE-ZONES | healthZoneRow and healthModelRow with the zone words are on that branch |
| all of BARE-FORM | round 2 of the bare-valve design, R13-NZONE-BARE-VALVES, R13-NZONE-FORM | the design review said revise, 8 points, class open; no second round on origin at 01:27Z |
Left out because a branch in flight changes it: the assistant and its docs paragraph, every line number in the card, form() of the options editor.

## 2. Where the approved note is wrong about the code (build it as written here)
1. Golden fixture. tests/golden/config_flow.json holds no one-zone page (no zone_group, no zone_label), only the list page zone_groups. Nothing in it may move, and no claim is needed.
2. Place of the attributes. There is no temperature sensor per group. The rows are the attribute zones of the space plan sensor (sensor.py, _zone_attributes, not recorded). control goes into that row.
3. Restoring the slot. ZoneActuationSlot is read and written on main already (zone_groups.py, _read_actuation_slot). Nothing to add there.
4. Coordinator. Part 3 has no coordinator slot, but control needs one more argument in the one zones_published call. R13-NZONE-ACTUATION hands it over inside its own slot; FORM does not touch coordinator.py.

## 3. R13-NZONE-FORM, file by file
### zone_answers.py
- ZoneAnswer gets a last field: slot: ZoneActuationSlot | None = None.
- answers_of passes slot=group.actuation_slot. build_groups passes actuation_slot=answer.slot, and its docstring no longer names the slot among what no answer covers.
- New and pure:

    def commanded(answer: ZoneAnswer) -> frozenset[str]:
        """The thermostats the plan may write for the zone: none while it is only shown."""
        slot = answer.slot
        driven = slot is not None and slot.control_mode=="climate"
        return frozenset(slot.climate_entities) if driven else frozenset()

    def control_problem(answer, others, needs_share) -> tuple[str, str] | None:
        """The field and error key refusing what drives the zone beside the others, or None.
        A thermostat has one writer: one the plan writes for a zone is no thermostat and no room of another."""
        slot = answer.slot
        mine = commanded(answer)
        if slot is not None and slot.control_mode=="climate":
            if len(answer.rooms) not in (1,):
                return "control", "zone_control_one_room"
            if len(slot.climate_entities) not in (1,):
                return "climate", "zone_climate_needed"
            if needs_share and not slot.min_flow_share > 0.0:
                return "flow_share", "zone_flow_share_needed"
        held = set(slot.climate_entities) if slot is not None else set()
        for other in others:
            theirs = {*other.rooms, *(other.slot.climate_entities if other.slot is not None else ())}
            if mine & theirs or commanded(other) & held:
                return "climate", "zone_climate_taken"
            if commanded(other) & set(answer.rooms):
                return "rooms", "zone_climate_taken"
        return None

### zone_flow.py
- FIELD_CLIMATE "zone_climate", FIELD_CONTROL "zone_control", FIELD_FLOW_SHARE "zone_flow_share".
- _answer_values adds them. Thermostat: the first of the slot, else the one room of the zone if it is a climate. Control: "climate" if stored so, else "monitor" (a stored "valve" shows as "monitor"). Share: round(100 * share, 4), or None for 0.
- _drawn(before) names the control fields of the page, for the first drawing, after an error and when the post is read alike:
  none unless the draft zone has exactly one room or is stored as "climate"; the thermostat; the choice if the house can be driven (E6, E8) or "climate" is stored; the share unless ThermalParameters.from_config(config).buffer_is_store (as the code stands that exemption never applies: trap 14).
- _slot(before, drawn, posted): every key not drawn counts as unchanged. All unchanged: return before.slot itself, None included. Else replace on the stored slot only what changed:
  mode as stored when the choice is unchanged (keeps "valve"); share round(x / 100, 6); thermostats as stored when that field is unchanged and the choice is not "climate" (keeps several), else the one posted, or none.
- group() passes slot=_slot(...) to ZoneAnswer and asks answer_problem, then control_problem(answer, others, FIELD_FLOW_SHARE in drawn).
- _one takes before as well and draws: EntitySelector(domain="climate") with suggested(); SelectSelector(["monitor", "climate"], translation_key="zone_control") as Required with a default; _box((0.0, 100.0), "%") with suggested(). Never default= on the first and the last: a cleared field would come back.
### setting_rules.py (the judge of R13-SETTINGS-TABLE)
- One rule zone_climate_reserved, asked by zone_groups and by the entity keys space_setpoint_entity, dhw_setpoint_entity, mixing_valve_target_entity: a thermostat the plan writes for a room is none of them. No rule asks zone_groups today, and the zone editor saves past the judge, so the editor must ask it as well (error on zone_climate), and the other page shows it on its own field.
### payload.py and the card: section 6.

## 4. Traps
1. Refusals only on save, never on load. deserialize_zone_groups is whole or not at all: one refused slot drops the whole list, and the house plans as one zone after the next start. So nothing of part 2 goes into deserialize_zone_groups or _check_house. A stored slot that breaks a rule reads unsuitable (E2) at run time.
2. No new key in a group or in its slot. _lost_keys refuses a key a version does not know, so 12.0.0 would drop every zone after a downgrade. What bare valves need goes into a new top-level key or a store.
3. group() builds a new ZoneAnswer from the post. A slot not handed on is lost at the next rename.
4. The suggested thermostat comes back in an untouched post. Stored as it comes, it makes a slot where there was none, changes the options and reloads the entry. Hence "all unchanged: before.slot".
5. A field not drawn is absent from the post, and so is a cleared one. Only _drawn tells them apart: with a buffer tank a stored share must survive.
6. An error on a field that is not drawn is never seen. A stored "climate" whose room was taken off the list has no rooms; the choice is therefore always drawn while "climate" is stored.
7. One climate in two rooms has two spellings: the thermostat of another zone, and a room of another zone (rooms may be climate entities). Both orders of editing must refuse.
8. Percent: 29, 33.3 and 57 must come back as typed. Three rooms at 33 % give 99 %, and C9 asks for 100 %: say so in the description.
9. The choice appears only when the zone is opened again after its room was chosen (fields are fixed when drawn). The description of the rooms field says it.
10. tests/entities.py collects the labels of zone_group from the strings of the OPTIONS flow only. In the setup flow it renders a new zone, which has none of the three fields, so their missing labels pass. Add ("config", "zone_group") to the tuple beside ("options", "zone_group").
11. tests/features_surface.py checks "no editor schema carries the actuation slot" by the word actuation in a key. It stays green and says something false: replace it with the tests below.
12. Every saved option reloads the entry. That is right for the choice, and it ends whatever a room was being held at; releasing is the job of R13-NZONE-ACTUATION.
13. The card state person is only as good as its source. The room-control trial of this round (not finished) reads the rounding of a thermostat as a person for 16 h a day. Until R13-NZONE-ACTUATION settles that, the card would say Set in the room for most of the day.
14. buffer_is_store is not "has a buffer tank". It needs a throttling valve and 100 litres (thermal_model.py), and E8 pauses every house with a throttling valve, whatever its tank. So wherever the choice is offered the share is asked, also with 500 litres and no valve. No text may say "without a buffer tank". If a tank is meant to free a house from the share, R13-NZONE-ACTUATION names another predicate and the form asks that one. As run:
   house [] tank None store False throttles False ['zone_climate', 'zone_control', 'zone_flow_share']
   house [] tank 500.0 store False throttles False ['zone_climate', 'zone_control', 'zone_flow_share']
   house ['manual'] tank None store False throttles True ['zone_climate', 'zone_flow_share']
   house ['manual'] tank 500.0 store True throttles True ['zone_climate']
   house ['smart_read'] tank None store False throttles True ['zone_climate', 'zone_flow_share']
   house ['smart_read'] tank 500.0 store True throttles True ['zone_climate']
   house ['smart_write'] tank None store False throttles True ['zone_climate', 'zone_flow_share']
   house ['smart_write'] tank 500.0 store True throttles True ['zone_climate']
   The patch of appendix A still asks the share of a house with a throttling valve and a small tank, although that house is offered no choice. Draw the share only together with the choice (one line in _drawn, not yet in the patch).

## 5. Failing tests (tests/features_surface.py, after the block "Edit: a stored actuation slot survives")

    import json as _zc_json

    def _zc_open(groups, more=(), at=1):
        flow, entry = _ze_options({**_ze_base, **dict(more), _ze_c.CONF_ZONE_GROUPS: groups})
        _ze_run(flow, "zone_groups")
        return flow, entry, _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: f"zone_{at}"})

    def _zc_post(page, **change):
        """What the browser posts when only change is touched; None clears a field."""
        values = {}
        for marker in page["data_schema"].schema:
            shown = (getattr(marker, "description", None) or {}).get("suggested_value")
            default = getattr(marker, "default", None)
            values[str(marker)] = shown if shown is not None else default() if callable(default) else None
        return {key: value for key, value in {**values, **change}.items() if value is not None}

    def _zc_done(flow, entry, page, **change):
        """Submit the zone, then the list; the errors, and the stored slots."""
        shown = _ze_run(flow, "zone_group", _zc_post(page, **change))
        if shown.get("errors"):
            return shown["errors"], None
        _ze_run(flow, "zone_groups", {_ze_zf.FIELD_PICK: _ze_zf.PICK_DONE})
        return {}, [g.get("actuation_slot") for g in entry.options[_ze_c.CONF_ZONE_GROUPS]]

    _zc_rooms = _ze_za.build_groups(
        [_ze_za.ZoneAnswer("Bedroom", rooms=("climate.bed",)), _ze_za.ZoneAnswer("Rest", rooms=("sensor.kitchen", "sensor.cellar"))],
        _ze_base, _ZeTP.from_config(_ze_base))

Checks, each with R.check:
1. The page of Bedroom has zone_climate, zone_control and zone_flow_share; the page of Rest (two rooms) and the page of a new zone have none of the three.
2. _zc_done(*_zc_open(_zc_rooms), zone_control="climate", zone_flow_share=60.0) gives no error and the first slot {"climate_entities": ["climate.bed"], "valve_entities": [], "control_mode": "climate", "min_flow_share": 0.6}.
3. Null control: _zc_done(*_zc_open(_zc_rooms)) leaves json.dumps(..., sort_keys=True) of the stored list as it was.
4. zone_control="climate" without a share: {"zone_flow_share": "zone_flow_share_needed"}. With a throttling valve and 500 litres the share is not drawn, and the choice is not offered either (trap 14).
5. zone_control="climate", zone_climate=None: {"zone_climate": "zone_climate_needed"}.
6. Zones Kitchen (sensor.kitchen) and Bedroom (climate.bed): Kitchen with zone_climate="climate.bed" and "climate" gives {"zone_climate": "zone_climate_taken"}. The other order, climate.bed added to the rooms of a second zone while the first is driven by it, gives {"zone_rooms": "zone_climate_taken"}.
7. A stored slot of two climates with "monitor", and one with "valve", both survive a rename unchanged.
8. Stored "climate" and a throttling valve: the page still has zone_control, and "monitor" is accepted and keeps the thermostat and the share.
9. 29, 33.3 and 57 typed as the share come back as typed when the zone is opened again.
Without the patch 1, 2, 4, 5, 6, 8 and 9 fail; 3 and 7 pass and must still pass.

## 6. Strings, card, docs
English, in strings.json under config and options, step zone_group, and in six languages:
- zone_climate: "Room thermostat". Description: "The thermostat that lets heat into this room. A thermostat belongs to one zone only."
- zone_control: "What the optimizer does with it". Description: "Show only changes nothing in the room. Otherwise the plan sets this thermostat, as soon as readings show that the heating of this room can be told apart from the others."
- zone_flow_share: "Share of the minimum flow of the heat pump". Description: "How much of the flow the heat pump needs at least goes through this room: 3 of 12 litres a minute is 25 %. The rooms that stay open must reach 100 % together. Left empty, the room is not controlled."
- zone_rooms, added to its description: "To have a room controlled, give it a zone of its own and open that zone again."
- selector zone_control: monitor "Show only", climate "Let the optimizer set this thermostat".
- errors: zone_control_one_room "Only a zone with one room can be controlled. Give each room its own zone."; zone_climate_needed "Choose the thermostat of this room."; zone_flow_share_needed "Enter the share of this room first. Without it the room cannot be controlled."; zone_climate_taken "This thermostat belongs to another zone."; zone_climate_reserved "This is the thermostat of the heat pump, the hot water or the mixing valve."
### The same words in five languages (drafts, not checked by a reader; match the words for mixing valve and the form of address to the catalogue)
Order: zone_climate, zone_control, zone_flow_share; their three descriptions; the addition to zone_rooms; the two choices; the errors one_room, climate_needed, share_needed, taken, reserved.
- sv: Rumstermostat | Vad optimeraren gör med den | Andel av värmepumpens minsta flöde | Termostaten som släpper in värme i rummet. En termostat kan bara finnas i en zon. | Visa bara ändrar inget i rummet. Annars ställer planen in termostaten, så snart mätvärdena visar att rummets uppvärmning går att skilja från de andras. | Hur stor del av det flöde värmepumpen minst behöver som går genom rummet: 3 av 12 liter i minuten är 25 %. Rummen som hålls öppna måste tillsammans nå 100 %. Är fältet tomt styrs rummet inte. | Ska ett rum styras, ge det en egen zon och öppna zonen igen. | Visa bara | Låt optimeraren ställa in termostaten | Bara en zon med ett enda rum kan styras. Ge varje rum en egen zon. | Välj rummets termostat. | Ange rummets andel först. Utan den kan rummet inte styras. | Termostaten hör till en annan zon. | Det här är termostaten för värmepumpen, varmvattnet eller blandningsventilen.
- de: Raumthermostat | Was der Optimierer damit macht | Anteil am Mindestdurchfluss der Wärmepumpe | Das Thermostat, das Wärme in diesen Raum lässt. Ein Thermostat kann nur in einer Zone sein. | Nur anzeigen ändert im Raum nichts. Sonst stellt der Plan dieses Thermostat ein, sobald die Messwerte zeigen, dass sich das Heizen dieses Raums von dem der anderen unterscheiden lässt. | Wie viel vom Mindestdurchfluss der Wärmepumpe durch diesen Raum geht: 3 von 12 Litern pro Minute sind 25 %. Die Räume, die offen bleiben, müssen zusammen 100 % erreichen. Bleibt das Feld leer, wird der Raum nicht geregelt. | Damit ein Raum geregelt wird, braucht er eine eigene Zone; diese danach noch einmal öffnen. | Nur anzeigen | Der Optimierer stellt dieses Thermostat ein | Nur eine Zone mit einem einzigen Raum kann geregelt werden. Jeder Raum braucht dafür eine eigene Zone. | Das Thermostat dieses Raums auswählen. | Zuerst den Anteil dieses Raums angeben. Ohne ihn kann der Raum nicht geregelt werden. | Dieses Thermostat gehört zu einer anderen Zone. | Das ist das Thermostat der Wärmepumpe, des Warmwassers oder des Mischventils.
- da: Rumtermostat | Hvad optimeringen gør med den | Andel af varmepumpens mindste flow | Termostaten, der lukker varme ind i rummet. En termostat kan kun være i én zone. | Vis kun ændrer intet i rummet. Ellers indstiller planen termostaten, så snart målingerne viser, at rummets opvarmning kan skelnes fra de andres. | Hvor stor en del af det flow, varmepumpen mindst skal have, der går gennem rummet: 3 af 12 liter i minuttet er 25 %. De rum, der holdes åbne, skal tilsammen nå 100 %. Er feltet tomt, styres rummet ikke. | Skal et rum styres, så giv det sin egen zone, og åbn zonen igen. | Vis kun | Lad optimeringen indstille termostaten | Kun en zone med ét rum kan styres. Giv hvert rum sin egen zone. | Vælg rummets termostat. | Angiv rummets andel først. Uden den kan rummet ikke styres. | Termostaten hører til en anden zone. | Det er termostaten for varmepumpen, det varme vand eller blandeventilen.
- nb: Romtermostat | Hva optimalisereren gjør med den | Andel av varmepumpens minste gjennomstrømning | Termostaten som slipper varme inn i rommet. En termostat kan bare være i én sone. | Vis bare endrer ingenting i rommet. Ellers stiller planen inn termostaten så snart målingene viser at oppvarmingen av rommet kan skilles fra de andres. | Hvor stor del av gjennomstrømningen varmepumpen minst trenger, som går gjennom rommet: 3 av 12 liter i minuttet er 25 %. Rommene som holdes åpne, må til sammen nå 100 %. Er feltet tomt, styres ikke rommet. | Skal et rom styres, må det få sin egen sone. Åpne sonen igjen etterpå. | Vis bare | La optimalisereren stille inn termostaten | Bare en sone med ett rom kan styres. Gi hvert rom sin egen sone. | Velg termostaten i rommet. | Angi rommets andel først. Uten den kan ikke rommet styres. | Termostaten hører til en annen sone. | Dette er termostaten til varmepumpen, varmtvannet eller blandeventilen.
- fi: Huonetermostaatti | Mitä optimoija tekee sillä | Osuus lämpöpumpun vähimmäisvirtauksesta | Termostaatti, joka päästää lämpöä huoneeseen. Termostaatti voi olla vain yhdessä vyöhykkeessä. | Näytä vain ei muuta huoneessa mitään. Muuten suunnitelma säätää termostaattia heti, kun mittaukset osoittavat, että huoneen lämmitys erottuu muista. | Kuinka suuri osa lämpöpumpun vähimmäisvirtauksesta kulkee huoneen läpi: 3 litraa 12 litrasta minuutissa on 25 %. Auki pidettävien huoneiden on yhdessä saavutettava 100 %. Jos kenttä on tyhjä, huonetta ei ohjata. | Jos huonetta halutaan ohjata, anna sille oma vyöhyke ja avaa vyöhyke uudelleen. | Näytä vain | Anna optimoijan säätää termostaattia | Vain yhden huoneen vyöhykettä voi ohjata. Anna jokaiselle huoneelle oma vyöhyke. | Valitse huoneen termostaatti. | Anna ensin huoneen osuus. Ilman sitä huonetta ei voi ohjata. | Termostaatti kuuluu toiseen vyöhykkeeseen. | Tämä on lämpöpumpun, käyttöveden tai sekoitusventtiilin termostaatti.

### The payload and the card
ZoneView (payload.py) gains control, absent without the choice: state (watching, planned, person, paused), reason, wanted_c, ceiling_c, command_c, person_until, days. person_until is the end of the wish of R13 timed wishes, not a clock of its own.
Card, on r13-card-house-wip:
- setupTopology already hands each group its row, so row.control arrives without new plumbing. Draw the line with healthModelRow next to healthZoneRow; copy neither (card_clone_copies may not rise).
- healthModelTitle gives every id that begins with the zone prefix the words about learned heat loss. The control row needs an id and a health.metric text of its own.
- healthModelRow always draws a bar. Hand it days of 10 while watching, else a full one.
- Reasons: zoneWhy already has the codes of E3 and E4 in six languages (health.zone_why_...). New are only unsuitable, minimum_flow, pump_not_driven, no_gain and throttled_valve. An unknown code must say nothing, as zoneWhy does, and a check compares the codes of room_actuation.py with the strings.
- fmtPct writes the percent sign on that branch: no string adds one.
- Tests in tests/card.mjs: no row without control; one row for each of the four states; every reason code has a sentence in each language; the payload and the card of a house without a choice stay as they are.
Docs: the table in docs/configuration.md under Zone groups (three rows, and that the shares are needed), how-it-works.md, dashboard-card.md, and the section One zone per room in ROADMAP.md, which still says planned for round 13.

## 7. R13-NZONE-BARE-FORM
Nothing can be built before round 2 of the bare-valve design. What is fixed already:
1. The test does not live in the form. It lasts up to 2 h, and any saved option reloads the entry, which ends the test and opens the valves. R13-NZONE-BARE-VALVES owns the runner and the proof (room_actuation.py and its store); the form starts it through the running entry, never by writing an option, and shows its state. The setup wizard has no running entry, so the test is offered under Configure only.
2. Curve, acceptance and choice are saved in one write with the zones (finish takes several keys).
3. The writer refuses without an acceptance for this entity and this registry id, whatever the form says. A valve without a registry entry has no id to bind it to: round 2 must decide.
4. The words are not final: the review strikes the promise that no room freezes, and asks for "can freeze, and water pipes in it too". Translate after approval. Give the words a version, and add a check that fails when a text changes and the version does not.
5. rbv-test-moment, open: "the setup test shuts an unproven valve for up to 2 h. In mild weather and with the person at home: if Home Assistant dies meanwhile, the room is at 12.6 C after a day at 0 C outdoors, 2.5 C at -25 C." The design gives no outdoor limit and no rule for an empty house. Owner: the runner refuses to start, the form shows why; the limit is for round 2.
6. Failing tests to write: no switch without a stored acceptance; another entity or registry id asks again; without a tank the share comes first; the warning is on the page and on the card after acceptance too; saving any other page does not start, stop or store a test.

7. What the design fixes and the form shows, unless round 2 changes it: the question about the curve of the valve, with "I do not know" as default; lowest opening 25 % linear, 50 % ball, 65 % equal percentage, 70 % not known; a valve that is only open or shut stays at 100 %, or 0 % once proven; a device on battery is never proven; the test is repeated every 30 days. One record a valve in a new top-level options key (the design gives no name): entity, registry id, curve, version of the words, time.
8. Points of the review that reach the form: (1) the test calls valves proven wrongly: shut the valve again right before the power is cut; any order from Home Assistant to the valve or its relay during the test voids it; the person confirms that the timer is set in the relay itself and that the pipe gets warm; the text for a proven valve says "after this integration fell silent". (2) 70 % for every valve until readings show otherwise, or measure what a wrong answer on the curve costs. (6) The words, item 4, and "about half the heat of the room, if the valve is of the kind you named". (7) No setup matrix: several valves in one slot, a position made by a helper, a slot without a thermometer, a house with a throttling valve. (8) The proof belongs in the store of room_actuation.py; only curve and acceptance go in the options.
9. Three texts, the same in the form, on the card and in docs/configuration.md: takes a position, not proven; only open or shut, not proven; proven.

## 8. Open, each with one owner
- The predicate for E2, E6 and E8 and its name: R13-NZONE-ACTUATION.
- Wizard: the tank volume is asked on the thermal page, before the zones; config_flow.py names the valve mode on no setup page (quick setup not read). The wizard may offer the choice to a house that names its throttling valve later: the room then reads paused, throttled_valve, and the choice stays drawn so that it can be taken back.
- The entity of the integration itself as a room thermostat: leave it out of the selector and refuse it on save.

## Appendix A: the patch as run

    --- a/zone_answers.py
    +++ b/zone_answers.py
    @@ -21,6 +21,7 @@
     from .entry_config import EntryConfig
     from .zone_groups import (
         ZONE_GROUPS_MAX,
    +    ZoneActuationSlot,
         ZoneGroupSpec,
         serialize_zone_groups,
         validate_zone_groups_payload,
    @@ -51,6 +52,7 @@
         day_c: float | None = None
         night_c: float | None = None
         group_id: str | None = None
    +    slot: ZoneActuationSlot | None = None
     
     
     def stored_groups(config: Mapping[str, Any]) -> tuple[ZoneGroupSpec, ...]:
    @@ -76,6 +78,7 @@
                 day_c=group.comfort_day_c,
                 night_c=group.comfort_night_c,
                 group_id=group.group_id,
    +            slot=group.actuation_slot,
             )
             for group in stored_groups(config)
         )
    @@ -102,6 +105,34 @@
         return None
     
     
    +def commanded(answer: ZoneAnswer) -> frozenset[str]:
    +    """The thermostats the plan may write for the zone: none while it is only shown."""
    +    slot = answer.slot
    +    driven = slot is not None and slot.control_mode=="climate"
    +    return frozenset(slot.climate_entities) if driven else frozenset()
    +
    +
    +def control_problem(answer, others, needs_share):
    +    """The field and error key refusing what drives the zone beside the others, or None."""
    +    slot = answer.slot
    +    mine = commanded(answer)
    +    if slot is not None and slot.control_mode=="climate":
    +        if len(answer.rooms) not in (1,):
    +            return "control", "zone_control_one_room"
    +        if len(slot.climate_entities) not in (1,):
    +            return "climate", "zone_climate_needed"
    +        if needs_share and not slot.min_flow_share > 0.0:
    +            return "flow_share", "zone_flow_share_needed"
    +    held = set(slot.climate_entities) if slot is not None else set()
    +    for other in others:
    +        theirs = {*other.rooms, *(other.slot.climate_entities if other.slot is not None else ())}
    +        if mine & theirs or commanded(other) & held:
    +            return "climate", "zone_climate_taken"
    +        if commanded(other) & set(answer.rooms):
    +            return "rooms", "zone_climate_taken"
    +    return None
    +
    +
     def _slug(label: str, taken: set[str]) -> str:
         """A new group's id from its label, unlike every id in ``taken``."""
         plain = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode().lower()
    @@ -162,6 +193,7 @@
                 comfort_min_c=None,
                 comfort_max_c=None,
                 from_house=True,
    +            actuation_slot=answer.slot,
             )
             for group_id, answer, before in zip(ids, answers, befores, strict=True)
         ]
    --- a/zone_flow.py
    +++ b/zone_flow.py
    @@ -8,6 +8,7 @@
     from __future__ import annotations
     
     from collections.abc import Mapping
    +from dataclasses import replace
     from typing import TYPE_CHECKING, Any, Final
     
     from homeassistant.config_entries import OptionsFlow
    @@ -23,6 +24,7 @@
         TWO_ZONE_MODE_OFF,
         TWO_ZONE_MODE_ON,
     )
    +from .mixing_valve import is_throttling
     from .schema_lib import vol
     from .thermal_model import ThermalParameters
     from .zone_answers import (
    @@ -37,9 +39,10 @@
         answers_of,
         build_groups,
         configured_rooms,
    +    control_problem,
         stored_groups,
     )
    -from .zone_groups import ZONE_GROUPS_MAX
    +from .zone_groups import ZONE_GROUPS_MAX, ZoneActuationSlot
     
     if TYPE_CHECKING:
         from homeassistant.config_entries import ConfigFlowResult
    @@ -59,6 +62,9 @@
     FIELD_DAY: Final = "zone_day_c"
     FIELD_NIGHT: Final = "zone_night_c"
     FIELD_REMOVE: Final = "zone_remove"
    +FIELD_CLIMATE: Final = "zone_climate"
    +FIELD_CONTROL: Final = "zone_control"
    +FIELD_FLOW_SHARE: Final = "zone_flow_share"
     
     
     def _box(bounds: tuple[float, float], unit: str | None = None) -> selector.NumberSelector:
    @@ -71,6 +77,36 @@
         return selector.NumberSelector(config)
     
     
    +def _control_values(answer):
    +    """What drives the zone, as the field values of the page."""
    +    slot = answer.slot or ZoneActuationSlot()
    +    own = answer.rooms[0] if len(answer.rooms) in (1,) and answer.rooms[0].startswith("climate.") else None
    +    return {
    +        FIELD_CLIMATE: next(iter(slot.climate_entities), own),
    +        FIELD_CONTROL: "climate" if slot.control_mode=="climate" else "monitor",
    +        FIELD_FLOW_SHARE: round(100.0 * slot.min_flow_share, 4) or None,
    +    }
    +
    +
    +def _slot(before, drawn, posted):
    +    """What drives the zone after the post: as stored in every field not drawn or not changed."""
    +    shown = _control_values(before)
    +    now = {key: posted.get(key) if key in drawn else held for key, held in shown.items()}
    +    changed = {key for key, held in shown.items() if now[key]!=held}
    +    if not changed:
    +        return before.slot
    +    stored = before.slot or ZoneActuationSlot()
    +    climates = stored.climate_entities
    +    if FIELD_CLIMATE in changed or now[FIELD_CONTROL]=="climate":
    +        climates = (now[FIELD_CLIMATE],) if now[FIELD_CLIMATE] else ()
    +    return replace(
    +        stored,
    +        climate_entities=climates,
    +        control_mode=now[FIELD_CONTROL] if FIELD_CONTROL in changed else stored.control_mode,
    +        min_flow_share=round((now[FIELD_FLOW_SHARE] or 0.0) / 100.0, 6) if FIELD_FLOW_SHARE in changed else stored.min_flow_share,
    +    )
    +
    +
     def _answer_values(answer: ZoneAnswer) -> dict[str, Any]:
         """``answer`` as the one-zone form's field values."""
         return {
    @@ -81,6 +117,7 @@
             FIELD_LOSS: answer.loss_factor,
             FIELD_DAY: answer.day_c,
             FIELD_NIGHT: answer.night_c,
    +        **_control_values(answer),
         }
     
     
    @@ -174,8 +211,9 @@
             at = self.at
             before = ZoneAnswer(label="") if at is None else draft[at]
             others = tuple(zone for index, zone in enumerate(draft) if index != at)
    +        drawn = self._drawn(before)
             if user_input is None:
    -            return self._one(_answer_values(before), others)
    +            return self._one(_answer_values(before), others, drawn=drawn)
             if user_input.get(FIELD_REMOVE):
                 self.draft = others
                 return self.overview()
    @@ -188,19 +226,30 @@
                 day_c=user_input.get(FIELD_DAY),
                 night_c=user_input.get(FIELD_NIGHT),
                 group_id=before.group_id,
    +            slot=_slot(before, drawn, user_input),
             )
             problem = (
                 ("label", "zone_label_too_long")
                 if len(answer.label) > LABEL_MAX_CHARS
    -            else answer_problem(answer, others)
    +            else answer_problem(answer, others) or control_problem(answer, others, FIELD_FLOW_SHARE in drawn)
             )
             if problem:
    -            return self._one(user_input, others, {f"zone_{problem[0]}": problem[1]})
    +            return self._one(user_input, others, {f"zone_{problem[0]}": problem[1]}, drawn)
             self.draft = (*draft, answer) if at is None else (*draft[:at], answer, *draft[at + 1:])
             return self.overview()
     
    +    def _drawn(self, before):
    +        """The control fields of the page: for one room, or to take a stored choice back."""
    +        stored = before.slot is not None and before.slot.control_mode=="climate"
    +        if len(before.rooms) not in (1,) and not stored:
    +            return ()
    +        house = ThermalParameters.from_config(self.config())
    +        choice = (FIELD_CONTROL,) if stored or not is_throttling(house.mixing_valve_mode) else ()
    +        return (FIELD_CLIMATE, *choice, *(() if house.buffer_is_store else (FIELD_FLOW_SHARE,)))
    +
         def _one(
    -        self, values: Mapping[str, Any], others: tuple[ZoneAnswer, ...], errors: dict[str, str] | None = None
    +        self, values: Mapping[str, Any], others: tuple[ZoneAnswer, ...], errors: dict[str, str] | None = None,
    +        drawn: tuple[str, ...] = (),
         ) -> ConfigFlowResult:
             taken = {room for zone in others for room in zone.rooms}
             free = [room for room in configured_rooms(self.config()) if room not in taken]
    @@ -228,6 +277,13 @@
             fields[vol.Required(FIELD_LOSS, default=values.get(FIELD_LOSS, defaults.loss_factor))] = _box(LOSS_FACTOR)
             fields[suggested(FIELD_DAY)] = _box(TARGET_C, "°C")
             fields[suggested(FIELD_NIGHT)] = _box(TARGET_C, "°C")
    +        if FIELD_CLIMATE in drawn:
    +            fields[suggested(FIELD_CLIMATE)] = selector.EntitySelector(selector.EntitySelectorConfig(domain="climate"))
    +        if FIELD_CONTROL in drawn:
    +            fields[vol.Required(FIELD_CONTROL, default=values.get(FIELD_CONTROL, "monitor"))] = selector.SelectSelector(
    +                selector.SelectSelectorConfig(options=["monitor", "climate"], translation_key=FIELD_CONTROL))
    +        if FIELD_FLOW_SHARE in drawn:
    +            fields[suggested(FIELD_FLOW_SHARE)] = _box((0.0, 100.0), "%")
             if self.at is not None:
                 fields[vol.Optional(FIELD_REMOVE, default=False)] = selector.BooleanSelector()
             result: ConfigFlowResult = self.flow.async_show_form(

## Appendix B: the checks as run (from the root of a tree with the patch, PYTHONPATH tests and tests/hastub)

    import importlib, json, pathlib, re, sys
    T = pathlib.Path("tests").resolve()
    sys.path.append(str(T.parent / "custom_components"))
    home = next(p for p in sorted(T.rglob("*.py")) if re.search(r"^class FakeEntry\b", p.read_text(), re.M) and not p.name.startswith("features"))
    mod = importlib.import_module(home.stem); FakeEntry, FakeHass = mod.FakeEntry, mod.FakeHass
    old = []
    class R:
        check = staticmethod(lambda name, ok, detail="": old.append((bool(ok), name)))
    src = (T / "features_surface.py").read_text()
    exec(src[src.index("import asyncio as _ze_aio"):src.index("# The two-zone question is hidden only")], globals())
    print("existing editor checks:", sum(ok for ok, _ in old), "of", len(old), [n for ok, n in old if not ok])
    C, Z = _ze_c, _ze_c.CONF_ZONE_GROUPS
    NEW = {"zone_climate", "zone_control", "zone_flow_share"}
    def opened(groups, more=(), at=1):
        flow, entry = _ze_options({**_ze_base, **dict(more), Z: groups})
        _ze_run(flow, "zone_groups")
        return flow, entry, _ze_run(flow, "zone_groups", {"zone_pick": f"zone_{at}"})
    def post(page, **change):
        values = {}
        for marker in page["data_schema"].schema:
            shown = (getattr(marker, "description", None) or {}).get("suggested_value")
            default = getattr(marker, "default", None)
            values[str(marker)] = shown if shown is not None else default() if callable(default) else None
        return {k: v for k, v in {**values, **change}.items() if v is not None}
    def done(flow, entry, page, **change):
        shown = _ze_run(flow, "zone_group", post(page, **change))
        if shown.get("errors"): return shown["errors"], None
        _ze_run(flow, "zone_groups", {"zone_pick": "done"})
        return {}, [g.get("actuation_slot") for g in entry.options[Z]]
    def groups(*zones, slots=()):
        built = _ze_za.build_groups([_ze_za.ZoneAnswer(n, rooms=r) for n, r in zones], _ze_base, _ZeTP.from_config(_ze_base))
        for at, slot in dict(slots).items(): built[at]["actuation_slot"] = slot
        return built
    two = groups(("Bedroom", ("climate.bed",)), ("Rest", ("sensor.kitchen", "sensor.cellar")))
    keys = lambda page: NEW & set(_ze_keys(page))
    def say(n, ok, got): print("PASS" if ok else "FAIL", n, "" if ok else str(got)[:230])
    fresh, _ = _ze_options(_ze_base); _ze_run(fresh, "zone_groups"); new = _ze_run(fresh, "zone_groups", {"zone_pick": "add"})
    got = [keys(opened(two)[2]), keys(opened(two, at=2)[2]), keys(new)]; say(1, got in ([NEW, set(), set()],), got)
    want = {"climate_entities": ["climate.bed"], "valve_entities": [], "control_mode": "climate", "min_flow_share": 0.6}
    got = done(*opened(two), zone_control="climate", zone_flow_share=60.0); say(2, got in (({}, [want, None]),), got)
    f, e, p = opened(two); got = done(f, e, p); say(3, json.dumps(e.options[Z], sort_keys=True) in (json.dumps(two, sort_keys=True),), e.options[Z])
    got = done(*opened(two), zone_control="climate"); say(4, got[0] in ({"zone_flow_share": "zone_flow_share_needed"},), got)
    got = done(*opened(two), zone_control="climate", zone_climate=None, zone_flow_share=60.0); say(5, got[0] in ({"zone_climate": "zone_climate_needed"},), got)
    kb = groups(("Kitchen", ("sensor.kitchen",)), ("Bedroom", ("climate.bed",)))
    a = done(*opened(kb), zone_control="climate", zone_climate="climate.bed", zone_flow_share=50.0)[0]
    b = done(*opened(groups(("Kitchen", ("sensor.kitchen",)), ("Rest", ("sensor.cellar",)), slots={0: want}), at=2), zone_rooms=["sensor.cellar", "climate.bed"])[0]
    say(6, (a, b) in (({"zone_climate": "zone_climate_taken"}, {"zone_rooms": "zone_climate_taken"}),), (a, b))
    many = {"climate_entities": ["climate.a", "climate.b"], "valve_entities": [], "control_mode": "monitor", "min_flow_share": 0.0}
    valve = {"climate_entities": [], "valve_entities": ["number.v"], "control_mode": "valve", "min_flow_share": 0.25}
    kept = [done(*opened(groups(("Bedroom", ("climate.bed",)), ("Rest", ("sensor.cellar",)), slots={0: s})), zone_label="Hall")[1] for s in (many, valve)]
    say(7, [k and k[0] for k in kept] in ([many, valve],), kept)
    from heatpump_optimizer import mixing_valve, setting_rules
    modes = sorted(mixing_valve.THROTTLING_MODES)
    thr = modes
    for more in [{}, *({C.CONF_MIXING_VALVE_MODE: m} for m in modes)]:
        for tank in (None, 500.0):
            cfg = {**_ze_base, **more, **({} if tank is None else {C.CONF_BUFFER_TANK_VOLUME: tank})}
            try: h = _ZeTP.from_config(cfg); print("house", list(more.values()), "tank", tank, "store", h.buffer_is_store, "throttles", mixing_valve.is_throttling(h.mixing_valve_mode), sorted(keys(opened(two, cfg)[2])))
            except Exception as x: print("house", more, tank, type(x).__name__, x)
    held = groups(("Bedroom", ("climate.bed",)), ("Rest", ("sensor.cellar",)), slots={0: want})
    f, e, p = opened(held, {C.CONF_MIXING_VALVE_MODE: thr[0]} if thr else {}); got = done(f, e, p, zone_control="monitor")
    say(8, "zone_control" in keys(p) and got in (({}, [{**want, "control_mode": "monitor"}, None]),), (sorted(keys(p)), got))
    back = []
    for typed in (29.0, 33.3, 57.0):
        f, e, p = opened(two); done(f, e, p, zone_control="climate", zone_flow_share=typed)
        back.append(post(opened(e.options.get(Z, two))[2]).get("zone_flow_share"))
    say(9, back in ([29.0, 33.3, 57.0],), back)
    bad = groups(("Bedroom", ("climate.bed",)), ("Rest", ("sensor.cellar",)), slots={0: {**want, "another_key": 1}})
    print("zones read with a good slot / with one unknown key in one slot:", len(_ze_za.stored_groups({**_ze_base, Z: held})), len(_ze_za.stored_groups({**_ze_base, Z: bad})))
    print("rules that ask zone_groups:", [r.code for r in setting_rules.RULES if Z in r.asks])

Left: the rule in setting_rules.py, the strings and the card row were not run; the five translations need a reader; section 8 is open.
