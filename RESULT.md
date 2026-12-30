Design review: revise c5546f3d5061b1c81f7ced1de3b0ea8276a40b4e architecture-unsound, class-open

Note read: `design.md` and `spike/` at c5546f3d506. Ground: d3371c25c8. No code, no pull request.

The page is the right shape: one table, no model, no solve, texts in one place. It cannot go to builders yet, because several rows would tell an owner that something is right when the program does not know, and one row states something untrue in the default setup. The table is a good base; the repairs are to about 12 rows, the step order and the write-path list.

How the facts were found: "run" means a script was run on the ground tree; "golden" means read out of `tests/golden/coord_*.json` at the ground; "read" means code read at the ground, not run. `spike/verify.py` passes there (50 rows, ids equal to the note); it checks that names exist, not what the values mean, and that is where the faults are. The six goldens are unsolved payloads without live sensors, so no row was seen on a real solved house.

## Revise points

1. **"Does the plan keep the lowest temperature" says Yes when nobody looked.** `design.md:105`, `:106`. `breach_of` returns None when no power cap, block or off step is in force: the figure is only written then (read: `optimizer.py:4840-4860`). Run: `breach_of({"mode": "auto", "predictive_info": {}}, "space")` gives None, the same as with no payload. A house whose pump is too small, or a very cold week, therefore gets "Yes, all the time ahead" under "The house is too cold", and the notice stays silent too. Wanted: figure absent reads "No limit holds the pump back in this plan", plus the lowest planned temperature as Shown; Fine only on a figure of 0.0. Test: figure absent, 0.0, above 0.
   Carry: r13-help-page
2. **Missing readings shown as fine.** The trap list (`design.md:155`) knows only `null`. These are not null:
   - `tank_now` (`:139`) does not list `reading_ok`. The payload holds the last value for ever after the sensor dies, a planned value, or the start value 55.0 (read: `coordinator.py:4333`, `tank_memory.py:236`; golden: `coord_dhw` has 55.0 °C and 37.5 min of shower with `reading_ok.dhw_temperature` false). The row says "55 °C, enough for 37.5 min of shower".
   - `water_out` (`:138`) is the same with 40.0, also in a house without a buffer tank (golden: all six).
   - `ready` (`:121`): `space_blocked`, `dhw_blocked` and `cooling` are False when no mode was read (read: `pump_signals.py:353-365`). The row says "Yes." It must ask `mode_source`.
   - `efficiency` (`:144`): `measured_cop` keeps its old value after the heat meter dies, and `cop_health.alarm` is False with 0 watched buckets (read: `accuracy.py:1504`, `coordinator.py:5488`). "As usual for this weather" needs a refusal of None, a fresh `measured_cop_at` and at least one watched bucket.
   - `power_limit` (`:123`): without a meter the headroom is computed from planned power, and before the first peak the limit is 0.0 (golden `coord_all_features`: `available` true, `headroom_kw` 0.0, `limit_kw` 0.0, `baseline_source` "planned power only (no meter)"). The row says "No. 0 kW are free."
   Wanted: each row names the key that proves its reading was read, and a test takes that proof away from every row that can be Fine and finds no Fine.
   Carry: r13-help-page
3. **"Pump control is off: the pump follows its own controls" is untrue in the default setup.** `design.md:113`, `:207`. `pump_duty_mode` is off by default and gates only the arbiter's set points and modes. With it off the program still switches the on/off switch, moves the heat curve, runs circulation and moves the mixing valve where these are chosen (read: `coordinator.py:5196`, `:5294-5308`, `pump_arbiter.py:1914`, `heat_curve.py:330`). The note calls this the most likely answer to F and J. An owner whose pump the program has just switched off is told the program did not do it. The same mistake sends `commands`, `obeyed` and `held` to "Not in this house". Wanted: the row lists each path as commanded, watched or not used, and the three rows depend on whether any path is live.
   Carry: r13-help-page
4. **A frost hold caused by a missing outdoor reading is filed as "Cannot tell".** `design.md:120`. With no reading the hold latches ON (read: `frost_hold.py:95-110`; on by default when a pump switch is chosen). That is the cause of the standstill, so it is Look here: "Yes: the outdoor sensor does not answer, so the pump is held to protect it."
   Carry: r13-help-page
5. **False alarms in normal houses.**
   - `tank_now` (`:139`) compares with `dhw_min_temperature`, which holds only inside the hot-water hours. Outside them the floor is `dhw_idle_min_temperature` (read: `dhw_planner.py:821`, `:846`; golden: 45 against 20). Every tank that cools between two windows would raise it.
   - `room_now` (`:132`) raises above the upper limit, so on every warm summer day. No verdict in the program does this, and section 1 (`:19-20`) names only the two lowest limits. Above the maximum is Shown. It must also read `reading_ok.upper_floor_temperature` (there is no key for the indoor sensor by that name), and not say "does not answer" where the room average supplies the value.
   - `obeyed` (`:117`) judges one step. The program's own notice needs a second miss in a row (read: `pump_arbiter.py:1419`), and the ledger has no exemption for defrosting. One step is a limit the page adds, against section 1. "A setting in the pump itself" is also wrong for `not-startable`: there the tank is already warmer than the pump's start temperature.
   - `ready`: a pump set to hot water only in summer raises Look here for symptom D, where it is right. Judge by the duty the symptom asks about.
   - `learning` (`:112`): pauses for defrosting or an open charge are normal and need nothing from the owner.
   Carry: r13-help-page
6. **The setup matrix does not cover the combi stores of the ground tree.** `design.md:212` says "layered or coil". The kinds are separate, layered, uniform, tank-in-tank and not asked (read: `const.py:1100-1106`); a coil is another thing. Uniform and tank-in-tank have no buffer reading at all, so `water_out` says "The tank sensor does not answer" of a sensor that cannot exist, or shows a planned value as measured. "Its own notice" exists only for "not asked". Table below.
   Carry: r13-help-page
7. **"It costs more than I expected" leaves out the likeliest cause.** `design.md:33`: `control` and `program_on` belong to A, B, D, F, G, J and not to E. An owner who only watches the plan saves nothing, and the page would not say so on top. #4239 below is such a house. Put both under E.
   Carry: r13-help-page
8. **The list of device writes is not complete, and a sibling design adds one.** `design.md:291-294`. Missing: the restorers that give a set point back (`number_restore.py:70`, `pump_arbiter.py:2301`, `heat_curve.py:149`) and the neutral write (`heat_curve.py:205`). These are the writes at a stop, a reload and a hand-back, when an owner most wants the reason. `design/r13-per-room-r5` part 2 adds `room_actuation.py`, which writes thermostats, and claims `coordinator.py` alone; steps 1 and 2 also change `coordinator.py`. Section 7 names only its part 3. Say which goes first and who adds the note for the thermostat writes, or the walk test turns that pull request red.
   Carry: r13-help-page
9. **Step 4 does not stand alone in a release.** `design.md:258-259`. It ships 26 rows and about 900 translation lines that nothing calls until step 5. Put the action and the text page of the options menu (step 7's one menu row) in step 4: then each step reaches an owner, and step 5 only adds rows.
   Carry: r13-help-page
10. **The report can still name a person or a home.** `design.md:83`, `:92`, `:119`, `:127`. Details under "The copied report".
    Carry: r13-help-page

## Decisions, not revise points

- decision: owner. Who may read the page. `design.md:191` and `:304` say "for administrators, as the Setup tab is". The Setup tab is drawn for everyone; only its editing controls are hidden, without any text in their place (read: card `:16535`, `:23367`, `:15786`). Input problems, the last step's verdict, the hot-water use and the return time are already open to every member through entity attributes. Recommendation: reading is open to every signed-in member, without entity ids and without the fault text; the report, those two fields and the buttons that open settings are for administrators. The person who is cold is often not the administrator, and "Ask the one who runs Home Assistant" leaves them with nothing. Until ruled, correct the comparison with the Setup tab.
  Carry: r13-help-page
- decision: owner. 50 rows or 28, below. The order asked for the full table, so this is not held against the note. Recommendation: 28.
  Carry: r13-help-page

## 1. Six real complaints

Each issue was read by this seat or by a helper agent. Few closed issues are complaints from a house; where there was none, an audit finding is used and marked. Most of these are fixed by now; the question is whether the page would have led to the cause.

| complaint | issue | cause it turned out to have | what the page says | reached |
|---|---|---|---|---|
| house too cold | #4438 (audit) | the warm-up after an absence was sized for the comfort at the present hour, not at the return | `away` "No", `plan_cold` "Yes, all the time ahead" (point 1), `room_now` below the limit if it is that cold | no, and `plan_cold` reassures wrongly |
| no hot water | #4242, #4243 | the pump did not deliver a charge that the plan required; its own start temperature matters, and its mode selector only repeats what was written to it | `tank_now` Look here, `next_charge` shows 10:45, `obeyed` has `no-rise` only when the tank was read at both ends of the step | partly: no row gives the start temperature beside the tank temperature |
| runs at a high price | #3849 | the stop between hot water and heating was priced at zero until learned, so 8 of 11 starts were avoidable | G: the reason now and the last commands; `starts` is listed only under H and E | partly: the effect, not the cause. Add `starts` to G |
| does not start | #3849 (its case 4, pull request #3848) | the plan had a hot-water run while the tank was above the pump's start temperature | F: `obeyed` with verdict `not-startable` | yes, once the text fits that verdict (point 5) and more than the last step is looked at |
| bill higher than expected | #4239 | the floor's heat estimate was lost at each restart, so extra heating was planned at dear hours; the house used the plan only | E: neither `control` nor any row on the estimate | no (point 7). The estimate is kept now (`slab_keep.py`), but no key says whether it was kept or started anew |
| nothing happens after a restart | #4456 (audit) | an armed test of the house was held in memory only and was gone | J: `refused` "Nothing since the start" | no. The page has no symptom for a restart; `plan_age` answers only a missing plan |

Result: 1 reached, 2 partly, 3 not. A defect in the program cannot always be named by a page, but it must not say Fine over it; that happens in the first row.

## 2. The smallest set: 28

Nothing an owner needs is lost: a merged row shows the worst of its parts and keeps their texts.

| new row | made of |
|---|---|
| Does the program run the pump | `program_on`, `control` |
| The plan: age, success, length | `plan_age`, `plan_made`, `plan_length` |
| Prices | `prices`, `price_link` |
| Weather and sun forecast | `weather`, `sun` |
| Reason and next heating of the water | `why_water`, `next_charge` |
| The pump itself | `pump_link`, `pump_fault`, `ready` |
| What holds the pump back | `held`, `quiet`, `power_limit`, `peak` |
| What you have set above the plan | `away`, `own_plan`, `boost` |
| Heat from elsewhere | `other_heat`, `second_source` |
| Rooms now | `room_now`, `each_room` |
| What was learned | `drift`, `learning` |
| Hot water now | `tank_now`, `use` |
| Set-up | `answers`, `setup_check` |
| unchanged, 15 rows | `plan_cold`, `plan_dhw`, `sensors`, `why_heat`, `commands`, `obeyed`, `starts`, `electric`, `valve`, `bacteria`, `saving`, `efficiency`, `notices`, `refused`, `versions` |

Dropped, since none changes what the owner does next: `defrost`, `last_hour`, `curve`, `water_out`. All four are Shown without a verdict; they can stay in the download.
`notices` repeats rows: the ignored write, the old price feed, the plan below its floor, the overdue bacteria heating. It should list only notices that no row on the page has shown.

## 3. Kinds of house

Judged from the code and the goldens, not on running houses.

| house | false alarm | not said to be absent, or wrong |
|---|---|---|
| radiators, no tank | `room_now` in summer | tank rows must ask the configuration: the payload has 55.0 and 40.0 without any tank |
| separate tank | `tank_now` between windows | tank without a sensor: 55.0 shown as fine |
| combi, layered | `tank_now` between windows | none more |
| combi, uniform | `tank_now` between windows | `water_out` blames a sensor that is not there |
| combi, tank-in-tank | `tank_now` between windows | the same |
| combi, not asked yet | none more | its notice is there, correct |
| two zones | none more | `room_now` is the upper floor only; say so. The lower floor has no row unless a room list exists |
| wood boiler | none: "the pump waits" is the cause | the text says "a stove or the sun", but the detector reads no sun (`external_heat.py`); take out the sun |
| on/off pump, control off | none more | point 3 |
| pump with its own mode | `ready` in summer | mode sensor silent: shown as "Yes" |
| peak fee, no peak yet | `power_limit` at 0 kW | point 2 |

## 4. Could not be told

Yes, a missing reading is shown as fine: `tank_now`, `ready`, `efficiency`, `power_limit`, `plan_cold` and `plan_dhw` (points 1 and 2); `water_out` shows an invented value. One more: `sensors` (`:107`) says "All {n} answer" from an empty problem list, which leaves out a silent source that only reports changes, such as the fault or connection sensor. Say "No problem seen in {n}". The rule "one check that fails gives Cannot tell" (`:196`) is right.

## 5. The copied report

Fields that can identify a home or a person:

- `pump_fault`, `{code}`: the raw text of the sensor, up to 160 characters (`fault_log.py:54`). Run: `diagnostics.redacted` leaves a serial number, a network address and a person's name in it, because it removes only values known from the settings. The note's "is caught there" is not so. Send the length and "text on the page", or a code that matches a short pattern.
- `away`, `{source}`: this is the entity id of the presence sensor, often a person's name (`away.py:701`), so the rule "numbers, times and codes" is broken by the row itself. Use person, calendar, action or by hand.
- `away`, the result itself: "Yes" with the time of the report says that the house is empty now, while the last line promises "when you are away" is left out. Leave the row out of the report and say so.
- `next_charge`, `{hours}`, and `quiet`: the household's daily hours. Not a name, but a routine. Leave out the hours, or name them in the last line.
- `diagnostics.redacted` skips values under 6 characters and rounded coordinates. The note's own rule for link errors (class and status, no message) is right and needed.

The remaining texts, notice titles and the five set-up answers were found clean.

## 7. Languages

The note is right: da, de, fi, nb and sv besides English, in `translations/` and in the card. The order was wrong. Question 1 of section 11 can be closed.
   Carry: dismissed: no sixth language exists in the tree

## 8. The seven steps

- 1, 2 and 3 stand alone through the download. 4 does not (point 9). 5, 6 and 7 do after that repair.
- Removal of the assistant: no function the page needs is removed; `redacted` stays, and only `redacted_published_sections` goes. Step 0 first is right for `services.py`, `config_flow.py`, the strings and the card. No `help` step or key exists yet, so no name collides.
- Card: after R12-OWNER-CARD-MODULES, as the note says.
- Zone work: collides in `coordinator.py` and in the write list (point 8).

## Notes for the fixer

- Steps 4 and 6 are estimated at 380 of about 400 lines. With 28 rows step 4 has room.
  Carry: r13-help-page
- `peak_threshold_kw` in the goldens is written as the largest float, not as infinity; the "no peak" test must take both.
  Carry: r13-help-page
- Compressor starts exist twice: a whole number for the plan, and `insight.compressor_starts` with month and lifetime. The number is 0 before any plan, so "0 in the plan" needs `optimization_status`.
  Carry: r13-help-page
- `sensors` lists entity ids in `input_problems`; the role label has to be looked up, and the id goes only to `where`.
  Carry: r13-help-page
- The null control of section 5 looks only for false alarms. Add its twin: a house with no live reading has no Fine row about a reading.
  Carry: r13-help-page

## Not done

No page was built or drawn, so preview images were not judged; the note has a text sketch only, and the card step owes light and dark, phone and desktop pictures. `spike/cost.py` was not run again. The code facts marked "read" were collected by helper agents with file and line; the plan verdict, the redaction and the goldens were run or read by this seat itself. This seat's own token count is not reported by the harness; the helper agents used about 700,000.
