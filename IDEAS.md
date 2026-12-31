# Ideas for round 13, from daily life in the house

Starting point: everyone who lives in the house, over a year. The list is in order of worth against effort, best first. Size: S, M, L, XL.

**If only three could be built:**

1. **The thermostat does what people think it does** (1). It is what everyone in the house reaches for first, and today it hardly does anything.
2. **A warning when the house is really getting cold** (2), together with the message page (4) it needs to reach anybody. Without this, no family should leave the heating to a program.
3. **One sentence that says whether all is well** (3). Small to build, read every day by everyone.

The thread through the whole list: the calculations are far ahead of what the people in the house get to see. Most ideas use facts the program already has. Ideas 1, 5, 10, 11 and 16 share one new part, a wish that applies for a limited time and then disappears; built once, the others become small.

How I looked: the guide and the documentation, all settings pages as texts, the entries, notices and events, 14 issues by outside users, the card with the project's own demonstration data in every view (wide and at phone size, light and dark, plus Swedish), and simulated winter, cold, summer and guest days in the project's own test house. Not done: a running Home Assistant, a real phone, or tests with people. Other products' pages could not be opened from here, so what is said about them comes from search extracts. Sums in example texts are made up unless a run is named.

## 1. The thermostat does what people think it does

- **Today:** Somebody is cold and turns the thermostat from 21 to 23. The number changes and almost nothing else does: the plan follows the day and night comfort temperatures on a settings page, not the thermostat. The change also stays until somebody turns it back.
- **Instead:** Turning the thermostat asks one question: for how long? 'Until tonight' (the default), 'until tomorrow morning', or 'always'. The plan really heats to the new number at once, the card says when it will be reached and roughly what it costs, and afterwards the house goes back to its normal times by itself.
- **Who gains, how often:** Everybody in the house, most of all those who never open the settings; several times a month in winter.
- **What it is worth:** Comfort and trust. The most natural thing anyone does with heating should work the first time.
- **What I saw:** The configuration guide says the target is what the thermostat shows and that the plan aims at day and night comfort (docs/configuration.md, comfort section). The code comment in price_tiles.py says the same: the schedule, not the target, is what the plan heats to. In the test house, one simulated mild and one cold winter day were run with 21 and with 23: the room became 0.1 degree warmer at most, for about 5 % more heat energy. Setting the thermostat writes a lasting setting (coordinator.py, async_set_target_temperature). tado asks for how long a manual change should last: until the next time block, a timer, or until resumed (support.tado.com, article 3405566, read as a search extract).
- **Which houses:** Every installation with or without a room sensor. With several zones it applies to the zone whose thermostat was turned. A house that never touches the thermostat keeps today's plan exactly.
- **Size:** M
- **Touches:** Thermostat entity, the comfort schedule the plan reads, the card, texts in six languages, documentation
- **Main risk:** People who set the target long ago and got used to it having no effect: the update must keep their plan as it is until the thermostat is next turned. A later turn-up in an expensive hour costs money, so the price is shown.
- **What would show it worked:** In the test houses, 21 to 23 for one evening raises the planned room temperature within hours and the plan is back to normal the next day; with no change made, every plan is identical to before.
- **Needs AI:** No

## 2. A warning when the house is really getting cold, or the pump does not do its job

- **Today:** There are warnings when the plan expects the house or the water to fall below the minimum, when a sensor goes silent and, if a fault sensor was picked, when the pump reports a fault. Nothing speaks up when the plan looks fine but reality does not: the pump was told to heat and draws no power, the room keeps falling, or the tank is cold when the morning showers start.
- **Instead:** One plain message, at most once per event: 'The heat pump should have been heating since 02:00 but is not running. The house is 18.4 degrees and falling about 0.3 an hour. Check the pump's display.' It comes hours before somebody wakes up cold, and a second one says when all is well again.
- **Who gains, how often:** Everybody; rarely needed, perhaps once a year, but it is the day they remember. Most valuable when the house is empty.
- **What it is worth:** Avoids a cold house, a cold shower and in the worst case frozen pipes. This is the greatest fear when software controls the heating.
- **What I saw:** A search of the code found alerts for predicted shortfalls (plan_breach.py), stale inputs and a pump fault input (fault_hold.py), and none that compares the ordered run with the measured power, or the measured room or tank temperature with the minimum.
- **Which houses:** Any heat source and any emitter. It needs a room sensor, a tank sensor or a power or running signal; each check works only where its sensor exists and stays silent otherwise.
- **Size:** M
- **Touches:** A small watcher beside the existing notices, one repair and one event, texts
- **Main risk:** False alarms. It must know about defrosting, open windows, quiet hours, a fuse limit and slow floors, and wait long enough before speaking.
- **What would show it worked:** Replaying recorded days gives no alarm on healthy days; a simulated dead pump is reported within two hours of the ordered start.
- **Needs AI:** No

## 3. One sentence that says whether all is well

- **Today:** The card's front shows price now, planned kWh, plan cost, projected savings and a score of 82 out of 100. It does not say whether the house will be warm, whether there is hot water, whether away is on or what happens next. With away switched on, the front looks exactly the same.
- **Instead:** On top of every view stands one sentence anyone can read: 'All is well. 20.9 degrees now, hot water for about four showers. Heating next at 02:00, when power is cheapest.' When something is off the same place says what and what to do. The sentence is also a sensor, so it can stand on a phone widget, a wall tablet or be read aloud. This goes beyond the house picture: a picture shows where the heat is, the sentence says whether to care.
- **Who gains, how often:** Everyone who opens the card for five seconds; daily.
- **What it is worth:** Trust and time. It answers the one question most people have.
- **What I saw:** shots/phone-tile-light.png and shots/phone-away-tile-light.png: seven figures, none of the four answers, and no trace of away. Simulated summer days: the explanation read 'idle for 19.8 h, above the floor and coasting', never 'no heating needed'.
- **Which houses:** Every installation; it uses only what the house already has. Without a room sensor or a tank the matching part is left out, and nothing else changes.
- **Size:** S
- **Touches:** Card, one text sensor built from facts already published, texts in six languages
- **Main risk:** A sentence that says 'all is well' when it is not. It must be built from measured values, and say 'I cannot see the room temperature' when a sensor is missing.
- **What would show it worked:** Five people who do not know the system can answer 'is it warm, is there hot water, what happens next' within ten seconds of seeing the card.
- **Needs AI:** No, the sentence is put together from fixed parts.

## 4. Messages to the phone, chosen in the settings

- **Today:** To get any message, the user must find and import a blueprint, create an automation from it, pick a phone and set the switches. Its texts are in English only, although the rest of the product speaks six languages.
- **Instead:** A settings page 'Messages': pick the phones, tick what you want to hear about (something is wrong, cold days ahead, coming home, the month's result), set quiet hours, press 'Send a test'. Texts follow the house's language, and tapping a message opens the card. Few by default: only 'something is wrong'.
- **Who gains, how often:** The one who set it up, once; everyone else each time something matters.
- **What it is worth:** Without it warnings reach nobody who is not looking. It is the way out for ideas 2, 6, 7 and 9.
- **What I saw:** notifier.py only fires events inside Home Assistant; the only texts for a person are in blueprints/automation/notifications.yaml and are English. docs/automations.md spends a page on explaining the steps.
- **Which houses:** Every installation. Existing automations and the blueprint keep working, and nothing is sent until a phone is picked.
- **Size:** M
- **Touches:** Settings page, message sender, texts in six languages, documentation
- **Main risk:** Too many messages make people switch them all off; and somebody using both the blueprint and the page would get them twice, so the page must say so.
- **What would show it worked:** A new user gets a test message on the phone within one minute, without leaving the settings.
- **Needs AI:** No

## 5. Hot water by a certain time, and a boost that says when it is ready

- **Today:** Pressing 'boost hot water for 2 hours' starts the pump, but nobody is told when the shower can start, only when the boost ends. A one-time wish such as 'I shower at 10:40 on Friday' has to be made by editing the weekly times and changing them back.
- **Instead:** Two simple things. The boost answers: 'Enough for two showers at about 17:35', and says so when it is done. And beside it is 'Hot water ready by...': pick a time today or tomorrow and one or several showers; the water is then heated in the cheapest hours before it, once, and the wish disappears afterwards.
- **Who gains, how often:** Anyone who showers, bathes a child or does the dishes outside the usual times; weekly in most homes.
- **What it is worth:** Comfort, and money: a planned wish uses cheap hours, a panicked boost does not.
- **What I saw:** Issue #4242, where an outside user asked for exactly '45 degrees by the time I shower' on one day. The boost switch only publishes when it started and when it ends (switch.py). In a simulated evening with twice the usual use the water was under 45 degrees for 2.25 hours inside the promised time.
- **Which houses:** Every house with a tank sensor. Without a sensor it gives a time marked as a guess. Houses without a hot water tank never see it.
- **Size:** M
- **Touches:** Hot water planner (a one-time demand window), boost, card, one action for automations and voice
- **Main risk:** The promise can be wrong if somebody draws water meanwhile; the time must follow the measured tank and be corrected openly.
- **What would show it worked:** In simulated and real days the tank reaches the asked level within 15 minutes of the promised time in nine cases of ten, and the weekly schedule is untouched afterwards.
- **Needs AI:** No

## 6. Coming home to a warm house, without having to remember

- **Today:** If the family leaves and somebody remembers to enter the return time, the house is warm when they come back. If 'away' starts by itself because all phones left, no return time is known: the house stays at 16 degrees until the first person walks in, and then takes hours to warm up.
- **Instead:** After a day away the phone asks once: 'When are you back?' with ready answers (tonight, tomorrow, Sunday, not sure). With 'not sure' the house starts warming when a phone is on its way home, if the family allows it. Before arrival: '20.5 degrees by 17:00, hot water ready.' A return time that passes with nobody home is asked about again instead of quietly heating an empty house.
- **Who gains, how often:** Families on weekends away and holidays; five to twenty times a year.
- **What it is worth:** Comfort at the worst moment to be cold, and more savings, because people dare to use away when they trust the return.
- **What I saw:** away.py starts the warm-up only when a return time is known; otherwise the lowered temperature holds until somebody is reported home. No text asks for a return time or tells of the arrival. Ngenic sells 'summer house warm on arrival' as a main use (App Store page, search extract).
- **Which houses:** Every installation; slow floor heating gains most. Without phones or a presence sensor it works from the time entered, as today.
- **Size:** M
- **Touches:** Away, phone messages (idea 4), the return time field, card
- **Main risk:** Asking too often, and trusting a phone that has lost its position. One question per absence, and never lower than today's away temperature.
- **What would show it worked:** In simulated weekends with every kind of heating the room is within half a degree of comfort at the arrival time; the question is asked at most once per absence.
- **Needs AI:** No

## 7. A day's notice before a cold spell

- **Today:** In a cold spell the house may go several degrees under the comfort temperature while still above the minimum. The explanation then only says 'above the floor and coasting'. People notice it as 'the heating is broken'.
- **Instead:** The day before: 'Minus 16 tomorrow night. The living room is expected to be 18.2 degrees at nine in the evening.' Two buttons: 'That is fine' and 'Keep it warmer, about 14 kronor extra'. If the pump cannot do more, it says so, so that a stove can be lit in time.
- **Who gains, how often:** Everyone in cold climates; three to ten times a winter.
- **What it is worth:** Comfort and trust, and the person pays knowingly instead of turning things off in anger.
- **What I saw:** Three simulated cold days (minus 8 to minus 16, the test house with a 17 degree minimum; a new installation starts at 19): the room was under 20 degrees in 42 of 45 daytime hours, lowest 18.1, and the pump still rested for hours. The plan's explanation did not mention it. The existing 'comfort at risk' event speaks only below the minimum.
- **Which houses:** Every heat source and emitter. Houses that hold their temperature never get the message. With a stove or a second source the message can suggest it.
- **Size:** M
- **Touches:** Forecast check on the finished plan, the what-if price that exists already, phone message, card
- **Main risk:** Wrong forecasts lead to false alarms; it speaks only when the expected drop is clearly larger than usual for that house.
- **What would show it worked:** In a winter's replay every drop of more than a degree and a half was announced at least twelve hours before, with no more than one false notice a month.
- **Needs AI:** No

## 8. One question instead of many knobs: how warm, and how much to save

- **Today:** The comfort page has 21 fields and the savings page 11. A person must tell apart target, day, night, warmest, coldest and 'allowed drop at night', then a strictness of 5.0 and a price weight of 1.0. No field says what it does to the bill or the room.
- **Instead:** One page with day temperature, night temperature and the hours, and one choice with three positions: 'Steady', 'Balanced', 'Save more'. Each shows what it means in this house: 'coldest evening about 19.5 degrees, about 60 kronor less a month'. All other fields remain under 'More', and are filled from the choice until somebody changes them.
- **Who gains, how often:** Every new user on the first evening, and every household that argues about the temperature.
- **What it is worth:** Time, and savings that people chose themselves. Few dare to change a number they do not understand.
- **What I saw:** Counted in the settings texts: comfort 21 fields, savings 11. The effective lowest temperature at night, 18.5 with the default values, is not shown anywhere: it must be worked out from two fields. The advisor already prices one degree, in 'keeping the house a degree cooler' (shots/phone-full-advisor-light.png).
- **Which houses:** Every installation. An existing house keeps every value it has and is shown as 'Own values'.
- **Size:** L
- **Touches:** Two settings pages, first-time set-up, the price estimates that exist, texts, documentation
- **Main risk:** The promised kronor are estimates; show a range and how sure it is. Three positions may not suit a very light or very heavy house, so they must be worked out per house and not be fixed numbers.
- **What would show it worked:** A new user sets it in under a minute, and can say beforehand how cold the evening will be; fewer questions about what the fields mean.
- **Needs AI:** No

## 9. When a sensor is renamed or replaced: a ready answer, one press

- **Today:** Somebody renames a sensor, changes its battery and pairs it again, or replaces the thermometer. The product then lacks it. It says so in a status light among dozens of others, learning pauses and the plan gets worse, but no repair notice appears.
- **Instead:** A repair notice after a sensible wait: 'The living room thermometer is gone since Tuesday. This one looks like its replacement: Living room 2. Use it?' One press and it is done. A plain rename is followed by itself.
- **Who gains, how often:** Everyone with battery sensors; once or twice a year each, often without being noticed today.
- **What it is worth:** Time and money: a plan working for weeks without its room sensor is a worse plan.
- **What I saw:** No repair text exists for a missing or unavailable input except the floor return and a few of the pump's own. Such an input is only watched for coming back (inputs.py) and shown in 'Input Problem'. The code does not listen for renames in Home Assistant.
- **Which houses:** Every installation, whatever the sensors.
- **Size:** M
- **Touches:** Input reading, a repair with a choice, the lookup used at set-up, texts
- **Main risk:** Suggesting the wrong sensor. It never swaps by itself except for a true rename, and shows both values side by side.
- **What would show it worked:** Rename: nothing is lost and nobody is asked. Replacement: solved from the notice in under a minute.
- **Needs AI:** No, name, type, room and a similar value are enough.

## 10. 'Guests' as a switch, from Friday to Sunday

- **Today:** There is away for an empty house, but nothing for a full one. With twice the people the hot water runs out, and the living room gets its night temperature at ten although everyone is still up.
- **Instead:** A switch 'Guests' with how many extra people and until when. Meanwhile more hot water is kept, evenings stay warm longer, and what is learned about the family's habits stands still, so a weekend with visitors does not confuse the following weeks. It ends by itself.
- **Who gains, how often:** Most families; five to fifteen times a year, always when it matters socially.
- **What it is worth:** Comfort, and less embarrassment. A small known extra cost instead of a boost forgotten on.
- **What I saw:** A search in the code, settings and card found no mention of guests. Doubling one evening's hot water in a simulated house took the tank from 55 to 40 degrees and kept it under 45 for more than two hours within the promised time. The Qvantum heat pump app has a guest option of this kind (qvantum.com/qapp, search extract).
- **Which houses:** Every installation; houses without a hot water tank get the longer evening only. Off means exactly today's behaviour.
- **Size:** M
- **Touches:** Hot water planner, comfort times, learning pause, a switch, card
- **Main risk:** Forgotten on: so an end time is required, at most two weeks.
- **What would show it worked:** In the same simulated evening with guests on, the water never falls under the promised temperature during the promised time, and the learned habits are unchanged afterwards.
- **Needs AI:** No

## Considered and left out

- Cooling in summer: large, a different product, and not asked for by the outside users I read.
- A chat that answers questions about the heating: fixed sentences do it (ideas 3 and 10 to 15), so by the owner's rule no AI.
- Prices per room and other divisions between people: more figures, no more comfort.

## Faults seen on the way (one line each, not proposals)

- Turning the thermostat from 21 to 23 used about 5 % more heat energy for 0.1 degree or less of warmth: solve the test house's winter day twice with only the target changed (part of idea 1).
- Text down to 8 pixels in the card's charts on a phone: open the card at 390 pixels wide and read the axis labels.
- A message that arises during the blueprint's quiet hours is dropped and not sent in the morning, because each event is fired once only (all but the comfort one): let an input go silent at 23:00 with the blueprint in use. Read in the code, not run.
- 'Above the floor' in the plan's explanation does not say which temperature the floor is: open 'Plan by reason' on a mild day.
