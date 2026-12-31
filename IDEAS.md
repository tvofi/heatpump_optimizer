# Improvements from the owner's side: results, control and trouble

Starting point: the owner who wants to know what it saves, why it did what it did, what to do when something is wrong, and how it fits with the rest of the house. The list is in order of worth against effort.

## How I looked

- Read the README and the setup and automation pages in full, and searched the rest of the documentation for each question.
- Opened the card in a browser with the repository's demo data: every page, 390 and 1280 pixels wide, light and dark, and also a fresh start and a stopped integration. Some figures in the pictures are example data and need not agree with each other.
- Listed all entities, services, notices and settings pages from the code.
- Ran the planner on simulated days (table below). These are planned days in a model house, not measurements in a real one, and each day starts where the last plan ended.
- Read the issues from outside users.
- Compared with Tado, Octopus Cosy, Homely, Ngenic and EMHASS from search results; the makers' own pages could not be opened from here.
- 'I found no ...' means a search of code and documentation. It should be checked once more before building.

| Four days in a row, last day shown | Cost, kr/day | Ordinary thermostat | Saved after stored heat | Energy, kWh | Mean daytime room |
|---|---|---|---|---|---|
| Cold, hourly prices, lowest 19 °C | 62 | 125 | 56 (45 %) | 70 against 85 | 19.5 °C |
| Cold, hourly prices, lowest 20.5 °C | 65 | 125 | 52 (42 %) | 72 against 85 | 20.9 °C |
| Mild, hourly prices, lowest 19 °C | 27 | 67 | 35 (52 %) | 34 against 41 | 20.6 °C |
| Mild, one flat price, lowest 19 °C | 49 | 62 | 3 (5 %) | 33 against 41 | 20.2 °C |
| Mild, day and night price, lowest 19 °C | 33 | 67 | 28 (42 %) | 33 against 41 | 20.3 °C |

The wish was 21 °C by day in every run. The currency and the prices are the test data's own, and its price differences are large.

## The ideas

### 1. The house stays warm even if Home Assistant stops

- **Today:** On expensive days the optimizer can hold the heat pump switched off for most of the day. If Home Assistant dies in those hours (a worn memory card, a failed update, a power fault), nothing outside it switches the pump back on. It is put right only at the next start, and I found no warning about this in the documentation.
- **Instead:** The optimizer tells the switch itself to come back on after a set time, and keeps extending that time while all is well. Where the switch cannot do that, the owner gets a ready recipe for the common relay types and a sign of life the relay can watch. A tested tick in the settings check says 'your house will heat again within 2 hours if Home Assistant stops'.
- **Who gains, how often:** Everyone who lets the optimizer switch the pump on and off. Rarely needed, but it is the worst day the product can cause.
- **Worth:** Avoids a cold house, frozen pipes and the fear of leaving for a week. Trust is what stops people giving control at all.
- **What shows the need:** Own run, a day at -8 to -16 °C with a lowest temperature of 17 °C: room heating is off from 05:00 to 23:00 and the room falls from 20.6 to 17.0 °C by midnight. A stop at 05:00 would simply let it go on falling. The code puts the pump back after an orderly stop and at the next start, not after a crash. Home Assistant forum users ask for the same safety: 'Fail-safe needed for climate control' and 'Shelly + ESPHome to act as a thermostat in case HA crashes'.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Pumps steered by a curve shift gain the same return to neutral where their controller supports a time limit. Plan-only installations are untouched.
- **Size:** M
- **Touches:** The way the switch is written, the settings check, one documentation page with recipes.
- **Main risk:** A pump that comes on when it was meant to rest. The time must be longer than an ordinary restart, and a deliberate 'off' by the owner must stay off.
- **What would show it worked:** Pull the plug on Home Assistant while the pump is held off: it runs again within the promised time, on each relay type listed.
- **Needs AI:** No.

### 2. A savings figure that says where the money came from

- **Today:** The savings page shows a month, a 'baseline', an 'actual' and a percentage. It does not say what the baseline house does, or how much was saved by buying in cheap hours and how much by the rooms or the tank being cooler.
- **Instead:** One sentence and three parts: 'Compared with an ordinary thermostat at your own temperatures: 310 kr from cheaper hours, 120 kr from a cooler house (0.9 degrees on average), 60 kr from hot water not kept hot all night.' Each part has a short explanation, and a range when the figure is modelled and not measured.
- **Who gains, how often:** Every owner, every month, and everyone who has to explain the purchase to somebody else in the house.
- **Worth:** Trust in the one number the product exists for. It also shows when the saving is really lost comfort, so people can choose with open eyes.
- **What shows the need:** Own run, four cold days with the normal settings: about 62 kr against 125 kr a day before the adjustment for stored heat, but 70 kWh against 85 kWh, and rooms at 19.5 °C on average in the daytime against a wish of 21 °C. Up to roughly a third of the gross difference comes from using less energy, not from better hours. At one flat price the plan still shows 5 % saved with rooms at 20.1 °C. Picture: shots/savings-1280-light.png, where nothing explains the table. Tado describes openly how its own savings estimate builds its comparison.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Without a power meter the parts are shown as estimates, as today.
- **Size:** M
- **Touches:** The monthly account, the savings page, the monthly message, one help text.
- **Main risk:** The split depends on the order in which the parts are counted. Choose one order, say so, and make sure the parts always add up to the total.
- **What would show it worked:** Run the same simulated month with the lowest temperature raised: the 'cooler house' part shrinks towards zero and the 'cheaper hours' part barely moves.
- **Needs AI:** No.

### 3. Messages on the phone without building anything

- **Today:** The optimizer notices that the house will be too cold, that a sensor has died or that prices are missing, but it sends nothing to a phone. The owner must first find, import and fill in a separate automation template. Notices inside Home Assistant are seen only by somebody who opens it.
- **Instead:** One question at the end of setup and one settings page: which phone, what matters (only what needs me / also the monthly result), and quiet hours. A message says what happened, whether the house still gets heat and what to do, and a second message says when it is over.
- **Who gains, how often:** Every owner. A few messages a year for a healthy system, and exactly the days that count for the others.
- **Worth:** The difference between hearing about a fault in ten minutes and noticing a cold bathroom the next morning.
- **What shows the need:** The integration raises five kinds of events and has 91 kinds of notices, yet I found no message sent to a phone by itself: the documented route is a template to import (docs/automations.md). The monthly message carries bare numbers and no finished sentence.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Nobody gets messages without choosing a phone, and the existing template keeps working.
- **Size:** S
- **Touches:** One settings page, the message sender, translations.
- **Main risk:** Too many messages. Start with 'only what needs me', join repeats and never send more than one a day about the same thing.
- **What would show it worked:** In a simulated month with one dead sensor and one cold spell the owner gets two messages and two all-clears, and nothing else.
- **Needs AI:** No.

### 4. Pause until a time you choose

- **Today:** The optimizer can be switched off, or set to a comfort or economy mode, but I found no end time for that and no reminder. Somebody who switches it off for a party or a service visit can leave it off for weeks and lose the savings without noticing. Extra heat already has a time limit; standing aside does not.
- **Instead:** A 'leave the pump alone' button with 'until tonight', 'until tomorrow morning' and 'until I say so'. The pump goes back to its own ordinary control, the card shows a countdown and the optimizer resumes by itself. If it has been off for three days it asks once whether that was the intention.
- **Who gains, how often:** Everybody now and then: service visits, guests, troubleshooting, an anxious family member.
- **Worth:** Lost savings avoided, and a safe way to answer 'is it the optimizer or the pump?'.
- **What shows the need:** The service list has a duration for extra heat (15 minutes to 8 hours) and none for the mode or for the main switch. A search of the code and the documentation for a reminder that it was left off found nothing. An app like Octopus' Cosy gives its users the same kind of direct on, off and boost buttons.
- **Which installations:** Every heat source, tank, emitter and number of rooms. 
- **Size:** S
- **Touches:** The main switch, the card's button row, one message.
- **Main risk:** Confusion with the existing 'block heating' button, which holds the pump off and does not hand it back. The two should be one control with clear names.
- **What would show it worked:** Pause for two hours in a test house: the pump's own settings return at once, and planning resumes at the promised minute, also after a restart in between.
- **Needs AI:** No.

### 5. Works with a fixed or day-and-night price, typed in by hand

- **Today:** Setup demands a Tibber account or a price sensor with a list of prices. An owner with a two-rate contract, or a fixed energy price with a grid fee that varies over the day, has no such sensor and cannot finish setup.
- **Instead:** A third choice at the first screen: 'I know my prices'. Type one price, or a price per time of day, with weekends and summer/winter if they differ. The existing grid fee and peak settings are added on top.
- **Who gains, how often:** Every household without hourly prices, all year round.
- **Worth:** Opens the product to a whole group. Day-and-night prices are easy to save on, and even with one price the peak fee, solar and hot-water planning have value.
- **What shows the need:** Own run, four mild winter days with 0.90 at night and 1.90 by day: 28 kr saved of 67 kr a day, against 3 of 62 at one flat price. The first screen refuses a price sensor without a series, and a flat price exists only as a comparison scenario. Germany's grid companies must offer three-level grid fees by time of day.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Households with hourly prices see one more choice in a list and nothing else.
- **Size:** S
- **Touches:** The first setup screen, the price reader, the first page of the documentation.
- **Main risk:** People forget to change the price when the contract changes. Ask once a year, and show the price in use on the card.
- **What would show it worked:** Set up a house with only a weather forecast and two typed prices: a plan appears in the first cycle and avoids the expensive hours.
- **Needs AI:** No.

### 6. One line that says whether the house is fine

- **Today:** The card opens with a price, energy, cost and a score of 82 out of 100. Nothing says in plain words whether everything is in order. At first start or after a fault it shows technical names of missing entities and advice to look in the developer tools.
- **Instead:** A top line in one of three states: 'All fine, next heating at 13:00', 'Works, but something needs you' or 'Act now: the house will get too cold', each with one reason and one button. While starting up it says 'Making the first plan, your heating runs as usual'. The same state is available to other automations.
- **Who gains, how often:** Everyone in the house, every time they look, above all those who did not install it.
- **Worth:** Seconds instead of a search through five pages, and fewer worried questions.
- **What shows the need:** Pictures: shots/unavailable-390-light.png and shots/nodata-390-light.png (long technical names broken in the middle of words, no word about whether the house gets heat), and shots/health-1280-dark.png, where a small '1 input problem' is the nearest thing to a verdict. All the integration's notices carry the same severity, so a missing price unit weighs as much as a failed hot-water disinfection.
- **Which installations:** Every heat source, tank, emitter and number of rooms. This goes beyond the planned help page: it is on the first view and can be used by other automations.
- **Size:** S
- **Touches:** The card's top line, a small status entity, an urgency for each existing notice.
- **Main risk:** A green line that is wrong is worse than none. It may say 'fine' only when prices, weather, plan and pump answer have all been checked recently.
- **What would show it worked:** Go through each existing notice in a test and check that the line shows the right state. Ask three people who have never seen the card 'is the house fine?'.
- **Needs AI:** No.

### 7. A trial period before it touches the pump

- **Today:** Without a control switch the integration only publishes a plan. An owner who dares not hand over control sees what is planned, but not what it would have meant for them at the end of the day, and nothing guides the step from watching to controlling.
- **Instead:** 'Try first' as a choice in setup. For two weeks nothing is written to the pump. Each evening one line: 'I would have run 02-05 instead of 07-10: about 14 kr less, coldest room 20.1 °C.' At the end there is a summary and a button: let it control, keep watching, or stop.
- **Who gains, how often:** Every new owner once, and existing ones after a big change such as a new pump.
- **Worth:** Removes the biggest hurdle, and finds a wrong setting before the house gets cold and not after.
- **What shows the need:** The quick start goes straight from installation to control, and I found no text that recommends watching first. Two of the control types do have a watch-only position, the simple on/off switch does not. The bug report in issue 4239 came from an owner who ran it as plan only.
- **Which installations:** Every heat source, tank, emitter and number of rooms. 
- **Size:** M
- **Touches:** Setup, the control switch, the comparison with what the house did, one summary page.
- **Main risk:** While the pump runs by its own rules, the 'would have' figure is a calculation. It must be called that, with a range.
- **What would show it worked:** Replay a stored test house in trial mode: nothing is written, and the evening line agrees with a run where control was on, within the stated range.
- **Needs AI:** No.

### 8. A change made by hand is respected for a while

- **Today:** If someone changes the set-point at the pump or in the pump's own app, the optimizer writes its own value back, again and again every five minutes. The advice in the notice is to switch the whole optimizer off first. To the person at the pump it looks broken.
- **Instead:** A hand change counts as a wish: it stands until the next morning or for a time the owner sets, the plan works around it, and the card says 'Changed by hand at 18:20, I follow it until 06:00', with a button to take control back now.
- **Who gains, how often:** Family members, installers and anyone who still uses the pump's own panel. A few times a month in the cold season.
- **Worth:** Less conflict at home. It is also the difference between a helper and something you fight.
- **What shows the need:** The notice text says it outright: 'the optimizer is the pump's only writer: it sends the value again every five minutes ... To change the pump by hand, turn Optimizer active off first.' The settings documentation says a set-point changed by hand is written back.
- **Which installations:** Every heat source, tank, emitter and number of rooms. It matters where the optimizer writes values to the pump, and changes nothing elsewhere.
- **Size:** M
- **Touches:** The part that writes to the pump, the card, one setting.
- **Main risk:** Telling a person from a pump that changes its own values. Begin with values that jump to something neither the pump nor the optimizer uses, and keep today's behaviour when unsure. Safety limits always win.
- **What would show it worked:** In a test house a hand change stays for the promised time, a pump that drops a value by itself is still corrected, and frost and hot-water safety still override both.
- **Needs AI:** No.

### 9. Look back at any day and see what happened

- **Today:** The card shows the coming 24 hours, and yesterday's plan against reality on the savings page. 'Why was it so cold on Tuesday morning?' or 'what did it do while we were away?' cannot be answered there.
- **Instead:** Arrows to step back day by day for at least two weeks, on the same chart: planned and real temperature, runs, price, cost and the reason at the time. A tap on a spot gives the sentence, for example 'Off 06:15-09:30: expensive hours; the room ended 0.6 °C lower than expected because the sun did not come out.' A 'save this day' button keeps it for a bug report.
- **Who gains, how often:** Everyone with a question after the fact, perhaps weekly in the first winter and monthly later. Also whoever has to help them.
- **Worth:** Turns 'I do not trust it' into an answer, and shortens support a lot: outside reports are full of hand-made tables of times.
- **What shows the need:** Issue 3849 lists eleven compressor starts by hand with times, temperatures and prices, simply to ask why. Issue 4242 rebuilds a Friday morning around a shower at 10:40. Recording the reasons is already decided; this is the place where people get to read them.
- **Which installations:** Every heat source, tank, emitter and number of rooms. 
- **Size:** M
- **Touches:** The stored record that is already decided, the card's chart, some storage.
- **Main risk:** Storage and load on small computers. Keep quarter-hours for two weeks and only a daily line after that.
- **What would show it worked:** Take the Friday in issue 4242 as a test day: a person who knows nothing about it finds the reason in under a minute.
- **Needs AI:** No.

### 10. Understands the usual price sources as they are

- **Today:** A price sensor is accepted only if it has the attributes raw_today and raw_tomorrow, or today and tomorrow. I found no reader for Home Assistant's own Nord Pool integration or for the other list shapes in common use. The owner gets 'publishes no price series' and must build a helper sensor in code.
- **Instead:** Setup finds the price integrations already in the house and offers them by name: 'Nord Pool, zone SE3, found. Use it?' It fetches tomorrow's prices the way each source offers them, and shows the day's price curve to confirm before going on.
- **Who gains, how often:** All new owners without Tibber, on the very first screen.
- **Worth:** Half an hour to an evening of work in template code, or a user who gives up at the first question.
- **What shows the need:** The error text in setup. Home Assistant's own page says that its Nord Pool entities give prices for the current day only and that tomorrow must be fetched by an action; a forum thread with the title 'Tomorrow's price unavailable with Nordpool core integration' shows people stuck there.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Existing price sensors keep working unchanged.
- **Size:** M
- **Touches:** The price reader and the first setup screen. One small reader per source, with a stored example of each.
- **Main risk:** Other projects change their format. Say clearly in a notice which source stopped being readable, and keep the example files under test.
- **What would show it worked:** With only the official Nord Pool integration installed, setup is finished without writing any code.
- **Needs AI:** No.
