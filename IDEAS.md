# Improvements from the owner's side: results, control and trouble

Starting point: the owner who wants to know what it saves, why it did what it did, what to do when something is wrong, and how it fits with the rest of the house. The list is in order of worth against effort.

## The three to build if only three were possible

1. **The house stays warm even if Home Assistant stops.** It protects against the worst day the product can cause, and it is what lets people dare to give control.
2. **A savings figure that says where the money came from.** The number is the reason to have the product, and today it can hide that part of it is cooler rooms.
3. **Messages on the phone without building anything.** All the watching is done already; it just does not reach the person who needs it.

## All ideas at a glance

| Rank | Idea | Size |
|---|---|---|
| 1 | The house stays warm even if Home Assistant stops | M |
| 2 | A savings figure that says where the money came from | M |
| 3 | Messages on the phone without building anything | S |
| 4 | Pause until a time you choose | S |
| 5 | Works with a fixed or day-and-night price, typed in by hand | S |
| 6 | One line that says whether the house is fine | S |
| 7 | A trial period before it touches the pump | M |
| 8 | A change made by hand is respected for a while | M |
| 9 | Look back at any day and see what happened | M |
| 10 | Understands the usual price sources as they are | M |
| 11 | 'Too cold' and 'too warm' buttons | S |
| 12 | Shows what the electric backup heater costs, and stops it when it was not needed | M |
| 13 | A diary of what was changed, what it did, and a way back | M |
| 14 | The plan as an ordinary calendar | S |
| 15 | One-off wishes: 'hot bath Saturday at 10', 'warm by 17 today' | M |
| 16 | Twelve sensors to begin with, the rest on request | S |
| 17 | One power limit that others in the house can set | M |
| 18 | Is this winter really cheaper than the last one? | M |
| 19 | Prove it: some days with, some days without | L |
| 20 | Choose comfort by its result, not by seven sliders | M |
| 21 | Knows that there is a home battery | L |
| 22 | Two heat pumps that share one fuse | L |

## How I looked

- Read the README up to the setup steps, the setup page and the first part of the automation page; the rest of the documentation was searched for each question, not read from start to end.
- Opened the card in a browser with the repository's demo data: every page, 390 and 1280 pixels wide, light and dark, and also a fresh start and a stopped integration. Some figures in the pictures are example data and need not agree with each other.
- Listed all entities, services, notices and settings pages from the code.
- Ran the planner on simulated days (table below). These are planned days in a model house, not measurements in a real one, and each day starts where the last plan ended.
- Read the opening text of twelve issues from outside users (the longest ones only in part, and not the comments).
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

Pictures worth a look: [savings page](shots/savings-1280-light.png), [savings on a phone, dark](shots/savings-390-dark.png), [card on a phone](shots/card-390-light.png), [plan on a phone](shots/plan-390-light.png), [why now](shots/plan-why-1280-light.png), [health](shots/health-1280-dark.png), [advice](shots/advisor-1280-light.png), [setup on a phone](shots/setup-390-light.png), [fresh start](shots/nodata-390-light.png), [stopped](shots/unavailable-390-light.png).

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

- **Today:** The savings page lists the month's bill line by line and compares it with 'a plain thermostat'. I found nothing that tells the owner which room temperature that thermostat holds, or how much was saved by buying in cheap hours and how much by the rooms or the tank being cooler.
- **Instead:** One sentence and three parts: 'Compared with an ordinary thermostat at your own temperatures: 310 kr from cheaper hours, 120 kr from a cooler house (0.9 degrees on average), 60 kr from hot water not kept hot all night.' Each part has a short explanation, and a range when the figure is modelled and not measured.
- **Who gains, how often:** Every owner, every month, and everyone who has to explain the purchase to somebody else in the house.
- **Worth:** Trust in the one number the product exists for. It also shows when the saving is really lost comfort, so people can choose with open eyes.
- **What shows the need:** Own run, four cold days with the normal settings: about 62 kr against 125 kr a day before the adjustment for stored heat, but 70 kWh against 85 kWh, and rooms at 19.5 °C on average in the daytime against a wish of 21 °C. Up to roughly a third of the gross difference comes from using less energy, not from better hours. At one flat price the plan still shows 5 % saved with rooms at 20.1 °C. Picture: shots/savings-1280-light.png, the monthly table with 'Baseline' and 'Actual' and no explanation beside it (the demo data lacks the itemised bill that the documentation describes above it). Tado describes openly how its own savings estimate builds its comparison.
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

### 11. 'Too cold' and 'too warm' buttons

- **Today:** If a room feels wrong, the owner must find the right temperature among target, lowest, highest, day and night, or start extra heat for a number of hours. The learning of comfort, which is off from the start, only listens to changes of the thermostat.
- **Instead:** Two buttons on the card, usable from any phone, wall switch or voice assistant. One tap changes the temperature by half a degree for the rest of the day and says what it costs: 'Warmer until 22:00, about 3 kr.' If the same wish comes three times at the same time of day, it asks whether to make it the rule.
- **Who gains, how often:** The whole family, weekly in the cold season.
- **Worth:** Comfort without learning any settings, and the clearest possible signal of what people actually want.
- **What shows the need:** The temperature page of setup has seven sliders (docs/setup.md). Rooms average 19.5 °C in the daytime in the four cold days I ran with the normal settings, where the wish was 21 °C: many will feel that and not know which slider to touch.
- **Which installations:** Every heat source, tank, emitter and number of rooms. With several room groups, the tap applies to the room it is given in.
- **Size:** S
- **Touches:** The card, two buttons, the short-term change that exists already for the thermostat.
- **Main risk:** A tap that heats at the most expensive hour. Show the price in the same moment and let a second tap undo it.
- **What would show it worked:** One tap changes the plan within a minute, the change ends by itself, and the third tap at the same hour gives the question.
- **Needs AI:** No.

### 12. Shows what the electric backup heater costs, and stops it when it was not needed

- **Today:** Many pumps have an electric heater that steps in on cold days or for hot water and uses two to three times the power for the same heat. The owner can name the signals for it, and the month's account can have a line for it, but I found no message that it ran, why, or what could have been done.
- **Instead:** 'The electric heater ran 11 hours this month: 64 kr more than the pump would have cost. 8 of the hours were hot water above 52 °C; lower the hot water by 3 degrees and it stays off.' A message comes the same day if it runs in mild weather, which usually means a fault.
- **Who gains, how often:** Owners of air-to-water and ground-source pumps with a built-in heater, which is common. A few times each winter.
- **Worth:** This is the classic hidden cost, and one of the few that can double a month's bill unnoticed.
- **What shows the need:** The settings documentation has separate fields for the space heater and the hot-water booster, and the monthly account a line for its energy, but the text search found neither a warning nor advice. A Homey user wrote about finding 'a hidden (and potentially expensive) problem' with a heat pump only by looking at such data.
- **Which installations:** Those with a signal for the heater, or a power meter that shows more than the pump can draw. Everyone else sees nothing new.
- **Size:** M
- **Touches:** The monthly account, the advice page, one message.
- **Main risk:** Wrong blame when the meter also covers something else. Give advice only when the heater's own signal, or a meter for the pump alone, is available.
- **What would show it worked:** In a simulated cold month with the heater on at known times, the hours and the cost agree with what was put in, and the advice names the right reason.
- **Needs AI:** No.

### 13. A diary of what was changed, what it did, and a way back

- **Today:** There are more than 200 settings on about 40 pages. When a house behaves differently from last month, nobody can see what was changed and when. One change cannot be undone; only the learned values and a full reset have a way back.
- **Instead:** A list: '12 Nov: lowest temperature 19 → 20. Since then +0.6 °C and about +4 kr a day, weather taken into account.' Each line has 'put back'. Updates of the integration, resets and changes accepted from the advice page are in the same list.
- **Who gains, how often:** Owners who experiment, everyone in the first winter, and whoever helps them.
- **Worth:** Courage to try things, and an end to 'it was better before, but I do not know what I did'.
- **What shows the need:** Counted in the settings texts: 223 fields. A search for change history or undo of settings found none.
- **Which installations:** Every heat source, tank, emitter and number of rooms. 
- **Size:** M
- **Touches:** Saving of settings, one page, a small stored list.
- **Main risk:** The effect of a change is easily confused with the weather. Say 'cannot tell yet' until there are enough comparable days.
- **What would show it worked:** Change three settings in a test house, put the second one back: only that one returns, and the line shows the right date and old value.
- **Needs AI:** No.

### 14. The plan as an ordinary calendar

- **Today:** The plan is published as sensors with long lists inside. To let the washing machine, the car or a wall display follow it, the owner must write code that digs in those lists.
- **Instead:** A calendar in Home Assistant named 'Heat pump plan', with events such as 'Heating 01:00-05:00, 24 kWh, cheapest hours' and 'Hot water 15:00-16:15'. It can be shown on any dashboard, read aloud, and used to start an automation without code, also some time before an event.
- **Who gains, how often:** Everyone who uses the plan-only way, all who have other automations, and families with a wall display.
- **Worth:** The easiest possible door to everything else in the house.
- **What shows the need:** Plan only is the smallest setup the README recommends, 'for your own automations to act on', and the examples need code or a template. I found no calendar among the integration's entities, only a holiday calendar that is read.
- **Which installations:** Every heat source, tank, emitter and number of rooms. 
- **Size:** S
- **Touches:** One new entity that reads the plan that is already there, and one page of examples.
- **Main risk:** The plan is made anew every half hour, so events move. Keep the running event steady and say that later ones are a forecast.
- **What would show it worked:** An automation built only by clicking starts a lamp ten minutes before the next hot-water run, also after the plan has moved.
- **Needs AI:** No.

### 15. One-off wishes: 'hot bath Saturday at 10', 'warm by 17 today'

- **Today:** Hot-water times and temperatures are weekly routines. For guests, a bath or an early trip the owner must change the routine and remember to change it back, or press 'extra hot water', which starts now and not in the cheapest hours before the time.
- **Instead:** 'I want hot water for a bath / 4 showers / 22 °C, ready by ...'. The optimizer finds the cheapest way there, says what it costs, and the wish disappears afterwards. It can also read such wishes from a calendar the family already uses.
- **Who gains, how often:** Families and people with irregular days, a few times a month.
- **Worth:** No cold shower for guests, and extra comfort bought in cheap hours instead of at the last minute.
- **What shows the need:** Issue 4242: an owner wanted 45 °C at 10:40 on one Friday, outside the usual times, and had 32-36 °C. The answer today is to write a short window into the weekly schedule. Only holidays and presence are read from calendars.
- **Which installations:** Hot-water wishes need a tank that the pump heats; warmth wishes work for every house.
- **Size:** M
- **Touches:** The times the plan must keep, the card, one service.
- **Main risk:** A wish that cannot be met in time. Say so at once, with the earliest time that is possible.
- **What would show it worked:** Give the wish from issue 4242 the evening before: the tank has 45 °C at 10:40, for less than an extra heating started at 09:00, and the weekly routine is unchanged on the next Friday.
- **Needs AI:** No.

### 16. Twelve sensors to begin with, the rest on request

- **Today:** One heat pump brings 92 named entities, and only about a dozen of them are hidden from the start. 'Room Separability' and 'Predictive Optimization Insight' stand beside 'Indoor Temperature' in the same list.
- **Instead:** A new installation shows about twelve that people use: status, next run, price now, saved this month, room and tank temperature, and the main controls. The rest are off and marked as details, and one switch in the settings turns on the whole set. Overlapping ones are joined.
- **Who gains, how often:** Every new owner on day one, and everyone who searches for the right sensor for a dashboard or an automation.
- **Worth:** A first impression that can be understood, and less for a small computer to store.
- **What shows the need:** Counted in the text file with names: 68 sensors, 6 on/off sensors, 9 switches, 7 buttons and two more. Marked hidden from the start: 11 sensors and one on/off sensor.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Existing installations keep everything exactly as it is.
- **Size:** S
- **Touches:** Which entities are on from the start and their category, the documentation, the names of the overlapping ones.
- **Main risk:** The card and the ready-made templates depend on some of them. Those must stay on, or the card must turn them on when it needs them.
- **What would show it worked:** A fresh installation shows at most fifteen entities outside the details group, and every page of the card still works.
- **Needs AI:** No.

### 17. One power limit that others in the house can set

- **Today:** The plan knows the main fuse and the monthly peak fee, but other systems cannot tell it 'you may use at most 2 kW until 18:00'. A signal from the grid company, a car charger's load balancer or a battery system therefore has to switch the pump off behind the optimizer's back.
- **Instead:** One input: a sensor or number with the power the pump may use now, and optionally a list for the coming hours. The plan heats before and after, the card says 'Limited to 4.2 kW by the grid company until 18:20', and the time does not count as a fault or disturb what is learned.
- **Who gains, how often:** Homes with a car charger, solar and battery control, or a contract that lets the grid company turn the pump down.
- **Worth:** No fighting between systems, fewer needless stops, and lower grid fees where such contracts exist.
- **What shows the need:** In Germany the grid company may turn a heat pump above 4.2 kW down to 4.2 kW but not off, in return for a lower fee. The field that sounds like it ('capacity limited') is the pump's own night-mode switch. The search found no input for a limit in kW.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Pumps with only on and off are held off where the limit is below what they need.
- **Size:** M
- **Touches:** Inputs, the plan's power ceiling, the card.
- **Main risk:** A sensor that is stuck at zero would stop the heating. An old value must expire, and frost safety goes first.
- **What would show it worked:** Send a two-hour limit to a test house: power stays below it, the room stays above its lowest temperature, and the learned values do not change.
- **Needs AI:** No.

### 18. Is this winter really cheaper than the last one?

- **Today:** The monthly figures compare with a calculated thermostat. The question at home is another: did we use less than before, although this January was colder?
- **Instead:** A page for the season: energy and cost this winter against the last, corrected for how cold it was and for the price level. 'You used 9 % less per cold day. The bill is 200 kr higher because power cost 30 % more.' Meter values from before the optimizer can be used if Home Assistant has them.
- **Who gains, how often:** Every owner, once a month to a few times a winter. It is what people tell their neighbours.
- **Worth:** The only comparison that needs no belief in a calculation, and it also shows a pump that is slowly getting worse.
- **What shows the need:** The monthly table keeps 24 months but shows no outdoor temperature beside them (shots/savings-1280-light.png), and December in the picture (example data) shows -2 % with no hint whether the weather was the reason.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Needs an energy meter for the pump and an outdoor temperature. Without them the page says what is missing.
- **Size:** M
- **Touches:** Home Assistant's stored statistics, one page, a simple correction for the weather.
- **Main risk:** Other things change too (people, rooms, insulation). Show the uncertainty, and let the owner mark such changes.
- **What would show it worked:** Two simulated winters with the same control and different weather and prices give 'no change' within the stated range.
- **Needs AI:** No.

### 19. Prove it: some days with, some days without

- **Today:** All savings are calculated against a thermostat that never ran. A doubtful owner cannot check it.
- **Instead:** An optional test over four to six weeks: the optimizer lets the pump run in the ordinary way on some blocks of days chosen in advance, within the owner's temperatures, and compares them with its own days, corrected for weather. The result is given with a range: 'Between 11 and 19 % cheaper, rooms 0.4 °C cooler.'
- **Who gains, how often:** Doubters, reviewers and the project itself. Once per house.
- **Worth:** A measured figure instead of a modelled one, and the best possible argument for the product. The cost is a few weeks with somewhat less saving.
- **What shows the need:** The documentation calls its own check of the monthly saving 'a low-side check, not a validation of the figure'. My runs show 5 to 52 % saved depending on price and weather, so one general promise cannot be made. No measured with-and-without comparison was found.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Needs a meter on the pump and that the optimizer has control.
- **Size:** L
- **Touches:** Control, the statistics, a page with the result. Best built after ideas 1, 2 and 4.
- **Main risk:** Heat stored in the floor carries over from one block to the next. Use blocks of several days and leave out the first day of each.
- **What would show it worked:** In simulated houses where the true saving is known, the range contains it at least nine times out of ten.
- **Needs AI:** No.

### 20. Choose comfort by its result, not by seven sliders

- **Today:** Setup asks for target, lowest, highest, day and night temperatures and the day's hours. The text says that a wide gap saves money, but not what the rooms will be like or what a step costs before the choice is made.
- **Instead:** Three choices with real consequences for this house and recent prices: 'Warmest: 20.8 °C on a cold day, 66 kr', 'Balanced', 'Cheapest: 19.5 °C, 63 kr'. The sliders remain behind 'adjust myself'.
- **Who gains, how often:** All new owners once, and everyone who is freezing and wonders what more warmth would cost.
- **Worth:** Many would pay the small difference if they knew it, and today they suffer or give up instead.
- **What shows the need:** Own run, cold days: raising the lowest temperature from 19 to 20.5 °C lifted the daytime average from 19.5 to 20.8 °C and cost about 4 kr a day, while the plan still saved 52 kr instead of 56. The advice page already prices one degree up or down, after the choice.
- **Which installations:** Every heat source, tank, emitter and number of rooms. Rooms with their own times keep them.
- **Size:** M
- **Touches:** The temperature page in setup and settings, and the existing price-a-change calculation.
- **Main risk:** On the first day the house is not yet known, so the figures are rough. Show them rounded, and offer the choice again after two weeks.
- **What would show it worked:** On the test houses, each choice gives a daytime average within 0.3 °C of what was promised.
- **Needs AI:** No.

### 21. Knows that there is a home battery

- **Today:** I found nothing about a home battery in the integration. It sees the grid price, not that the evening's power comes from a battery filled at noon, and not that solar power it calls 'surplus' is on its way into that battery.
- **Instead:** Three facts about the battery are enough: its charge now, its size and whether it follows prices. The plan then values the power correctly, does not take sun the battery would make better use of, and shows its own needs ahead for the battery's planner. It never controls the battery.
- **Who gains, how often:** Homes with solar and a battery, a growing group, all year round.
- **Worth:** Avoids two clever systems working against each other, such as emptying the battery to warm up a tank that sunshine would have heated for free next day.
- **What shows the need:** 'Thermal battery' in the sensor list means the heat in the house and may well mislead a battery owner. Search for home battery or for other energy planners in the documentation gave no hits. EMHASS, a free planner for Home Assistant, plans battery and heat pump together.
- **Which installations:** Only homes with a battery; every other plan stays the same to the last digit.
- **Size:** L
- **Touches:** The price of each hour, the solar surplus, the setup page for solar.
- **Main risk:** Batteries follow rules nobody can see. Start by only valuing the power, and stop using the battery's data as soon as it does not act as expected.
- **What would show it worked:** A simulated home with sun and battery, with and without the knowledge: the total bill for the house is lower, and never higher than today's on any of the test days.
- **Needs AI:** No.

### 22. Two heat pumps that share one fuse

- **Today:** A second pump is a second installation with its own plan. I found nothing that makes them take turns, so both can choose the same cheapest hour and together set the month's highest peak.
- **Instead:** The installations in one home know of each other. They share the fuse and the peak limit, one goes first and the other plans around it, and the card shows both in one picture with one saved total.
- **Who gains, how often:** Houses with two pumps, a guest house or a workshop. A small group, but affected every cold day.
- **Worth:** One avoided peak can be worth 30-90 kr per kW and month under the peak fees described in the README, and it avoids a blown main fuse.
- **What shows the need:** Setup says that a second pump gets a second entry; a search for shared fuse or peak found no coordination. In my runs the plan uses full power (6 kW) in the cheapest hours, which is exactly when a second one would too.
- **Which installations:** Homes with one pump see no difference.
- **Size:** L
- **Touches:** The peak and fuse limits, the order in which plans are made, the card.
- **Main risk:** If one plan fails, the other must not wait for it.
- **What would show it worked:** Two simulated pumps behind one fuse: the joint peak stays under the limit on the coldest day and both houses stay warm.
- **Needs AI:** No.

## Defects seen on the way

- With one flat price all day, planned heating is still explained as 'cheap price'. See it: plan a mild winter day with every price set to 1.50 and read the reasons.
- On a 390 pixel wide phone the last choice above the plan chart ('Space') is cut off at the right edge: shots/plan-390-light.png.
- On the same width a temperature in the setup drawing is cut to '47.': shots/setup-390-light.png.
- The first-start and stopped messages break technical names in the middle of words: shots/nodata-390-light.png and shots/unavailable-390-light.png.
- In the plan chart the label 'Hot water' covers part of the first run, and '20.9 °C' lies on top of a curve: shots/plan-1280-light.png.
- With the demo data the card shows a plan cost of 31.46 and its own 'saved plan' says 33.01, while the parts add up to 30.64. The cause is not checked and may be the demo data.
- The README names ENTSO-E as an example of a price sensor with raw_today and raw_tomorrow. Not checked against that integration; worth a look, since the reader accepts only those names and today/tomorrow.
