# Ideas for round 13, from daily life in the house

Starting point: everyone who lives in the house, over a year. The list is in order of worth against effort.

## 1. The thermostat does what people think it does

- **Today:** Somebody is cold and turns the thermostat from 21 to 23. The number changes and almost nothing else does: the plan follows the day and night comfort temperatures on a settings page, not the thermostat. The change also stays until somebody turns it back.
- **Instead:** Turning the thermostat asks one question: for how long? 'Until tonight' (the default), 'until tomorrow morning', or 'always'. The plan really heats to the new number at once, the card says when it will be reached and roughly what it costs, and afterwards the house goes back to its normal times by itself.
- **Who gains, how often:** Everybody in the house, most of all those who never open the settings; several times a month in winter.
- **What it is worth:** Comfort and trust. The most natural thing anyone does with heating should work the first time.
- **What I saw:** The configuration guide says the target is what the thermostat shows and that the plan aims at day and night comfort (docs/configuration.md, comfort section). The code comment in price_tiles.py says the same: the schedule, not the target, is what the plan heats to. Setting the thermostat writes a lasting setting (coordinator.py, async_set_target_temperature). tado asks for how long a manual change should last: until the next time block, a timer, or until resumed (support.tado.com, article 3405566, read as a search extract).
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

