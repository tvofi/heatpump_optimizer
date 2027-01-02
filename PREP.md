# R13-NZONE-FORM and R13-NZONE-BARE-FORM: build sheet

Read at main 33fe6194ce, plan/r13 c789cdac7b, roster 9a6fa3a5d8, design/r13-per-room-r5 50a1936267, design/r13-nzone-bare-valves 5c1eea0a68,
r13-settings-table-wip 76ab98b615, r13-nzone-publish-wip 92b07e15ad, r13-card-house-wip 76c4a1b833.
Everything here is READ in the code or quoted. The patch and the tests are written out but were NOT RUN: run them first, red without the patch and green with it.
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
  none unless the draft zone has exactly one room or is stored as "climate"; the thermostat; the choice if the house can be driven (E6, E8) or "climate" is stored; the share unless ThermalParameters.from_config(config).buffer_is_store.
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
4. zone_control="climate" without a share: {"zone_flow_share": "zone_flow_share_needed"}. With a tank that is a store the field is not drawn and the same post is accepted.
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
- zone_rooms, added to its description: "To have a room controlled, give it a zone of its own, save it and open it again."
- selector zone_control: monitor "Show only", climate "Let the optimizer set this thermostat".
- errors: zone_control_one_room "Only a zone with one room can be controlled. Give each room its own zone."; zone_climate_needed "Choose the thermostat of this room."; zone_flow_share_needed "Without a buffer tank a room can only be controlled when its share of the flow is entered."; zone_climate_taken "This thermostat belongs to another zone."; zone_climate_reserved "This is the thermostat of the heat pump, the hot water or the mixing valve."
ZoneView (payload.py) gains control, absent without the choice: state (watching, planned, person, paused), reason, wanted_c, ceiling_c, command_c, person_until, days. person_until is the end of the wish of R13 timed wishes, not a clock of its own.
Card, on r13-card-house-wip:
- setupTopology already hands each group its row, so row.control arrives without new plumbing. Draw the line with healthModelRow next to healthZoneRow; copy neither (card_clone_copies may not rise).
- healthModelTitle gives every id that begins with the zone prefix the words about learned heat loss. The control row needs an id and a health.metric text of its own.
- healthModelRow always draws a bar. Hand it days of 10 while watching, else a full one.
- Reasons: zoneWhy already has the codes of E3 and E4 in six languages (health.zone_why_...). New are only unsuitable, minimum_flow, pump_not_driven, no_gain and throttled_valve. An unknown code must say nothing, as zoneWhy does, and a check compares the codes of room_actuation.py with the strings.
- fmtPct writes the percent sign on that branch: no string adds one.
- Tests in tests/card.mjs: no row without control; one row for each of the four states; every reason code has a sentence in each language; the payload and the card of a house without a choice stay as they are.
Docs: the table in docs/configuration.md under Zone groups (three rows, and that without a tank the shares are needed), how-it-works.md, dashboard-card.md, and the section One zone per room in ROADMAP.md, which still says planned for round 13.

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
- Whether the tank and the valve are known in the wizard before its zones page: read before drawing the share there.
- The entity of the integration itself as a room thermostat: leave it out of the selector and refuse it on save.

Left: run the patch of section 3 and the nine checks of section 5, write the five translations of section 6, read the open points of section 8.
