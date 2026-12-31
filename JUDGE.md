# Judge of the ideas for round 13

65 ideas from three seats became 41 cards: 10 yes for round 13, 27 later, 4 no. No whole idea was dropped as false or as already existing; four claims were corrected, and the parts already decided for round 13 were folded in. CARDS.json holds the cards in this order.

Checked against main at 9fdad610b6dd, by reading code and guides, with twelve one-day plans in the project's test house, and in the seats' pictures. Not done: a running Home Assistant, a real pump, a real phone. Money is in the test data's currency. 'Not found' means a search of code and guides.

## Ranking

| Rank | Card | Say | Effort | Seats | Reason |
|---|---|---|---|---|---|
| 1 | Turning up the thermostat warms the house (`thermostat`) | yes | L | seat1:1, seat2:1 | Two seats put it first, and own runs confirm it. Only linking the two settings is not enough: asking for 23 instead of 21 by day warmed the simulated house by at most 0.2 degrees, so the plan must also hold a wish more firmly. Must go together with the honest savings figure. |
| 2 | Heat returns if Home Assistant stops (`safe-if-stopped`) | yes | M | seat3:1 | The greatest possible harm, and the code confirms the gap: only an orderly stop switches the pump back on. Start with the warning and the recipes, then the timer. |
| 3 | Show where the saving comes from (`honest-saving`) | yes | M | seat1:8, seat3:2 | Own runs: asking for 23 instead of 21 by day left the house at most 0.2 degrees warmer, while the promised saving rose from 57 to 79 on a cold day and from 33 to 54 on a mild one. Part of the needed record, the cost of cooler rooms, is already kept but not shown. |
| 4 | Messages to the phone without building anything (`phone-messages`) | yes | M | seat1:9, seat2:4, seat3:3 | All three seats had it. The watching exists; only the last step to a person is missing. |
| 5 | Warn when the house really gets cold (`cold-alarm`) | yes | M | seat2:2, seat2:20 | No such check was found in the code. It needs the phone messages to be worth much, so it comes right after them. |
| 6 | One line: is all well? (`all-well`) | yes | M | seat1:2, seat1:17, seat2:3, seat2:14, seat3:6 | All three seats had it. It belongs in the planned house picture for the card: the picture shows where the heat is, the line says whether to care. The house should also get its own temperature scale, since today it shares one from -20 to 60. |
| 7 | Type in a fixed or day-and-night price (`typed-prices`) | yes | M | seat1:4, seat3:5 | It opens the product to new homes without touching how the plan is made. In a seat's simulated days a day-and-night price still saved about 40 percent, a flat price about 5. |
| 8 | Pause it until a time you choose (`pause`) | yes | S | seat2:19, seat3:4 | Small, safe, and two seats had it. It gives others in the house a way out without breaking anything. |
| 9 | Say when figures are still guesses (`still-learning`) | yes | S | seat1:5, seat2:13 | The figures exist already. Build it in the same work as the all is well line. |
| 10 | One calm release a month (`calm-releases`) | yes | S | seat1:6 | The count is confirmed. It costs almost nothing in the product, but it changes the present order that a release follows a few repairs or one new feature, so it is a rule for you to change. |
| 11 | Watch first, then hand over control (`trial-first`) | later | M | seat1:3, seat3:7 | Two seats had it and it is worth doing first in the next round. It must wait for the honest saving, or its summary would promise too much. |
| 12 | Find the price source by itself (`price-sources`) | later | M | seat1:4, seat3:10 | Real, but each source is lasting upkeep, and typed prices help more people for less. Take only the official Nord Pool first. |
| 13 | Hot water ready by a chosen time (`hot-water-by`) | later | M | seat1:14, seat2:5, seat3:15 | All three seats had it and a user asked for it in issue 4242. The hot water planner is already being rebuilt in this round, so it should come right after. |
| 14 | Show fewer sensors to new users (`fewer-entries`) | later | M | seat2:18, seat3:16 | It simplifies and two seats had it. The card is being rebuilt in this round and decides which entries it needs, so choose them after that. |
| 15 | Everyday words on the front (`plain-words`) | later | S | seat1:19, seat2:17 | The text work already planned for round 13 corrects these texts. Give it the list now; only the check is new and can follow. |
| 16 | Choose comfort by its result (`comfort-choice`) | later | M | seat2:8, seat3:20 | Two seats had it. In own runs the lowest temperature is the setting that really moves the room, so this is useful, but it needs the thermostat and savings work first to be true. |
| 17 | A day's notice before a cold spell (`cold-spell`) | later | M | seat2:7 | Good, but it stands on three things that come first: phone messages, a thermostat that works and the all is well line. |
| 18 | Buttons: too cold and too warm (`feel-buttons`) | later | M | seat1:7, seat2:16, seat3:11 | All three seats had it, but the buttons do nothing until the thermostat does. When it works, they are a small step. |
| 19 | Show what the electric heater costs (`backup-heater`) | later | M | seat3:12 | Clear money for those it concerns, and it fits well after phone messages. Stopping the heater by itself is left out, because it may be the only heat on the coldest day. |
| 20 | Look back at any day (`look-back`) | later | M | seat3:9 | That the reasons are recorded is already decided for round 13; this only adds the place to read them. It is empty until the record has run for a while. |
| 21 | Help when a sensor is replaced (`sensor-replaced`) | later | M | seat2:9 | Useful, with little danger. The most important half, hearing about it, comes with phone messages. |
| 22 | Come home to a warm house (`coming-home`) | later | M | seat2:6 | It needs phone messages first. Ask for the time as the first step and leave the phone's position for later. |
| 23 | See and undo changes to settings (`settings-diary`) | later | M | seat1:15, seat3:13 | Two seats had it. Leave out the part that tells what each change caused, since weather hides it and it would often be wrong. |
| 24 | Fewer notices, by urgency (`fewer-notices`) | later | M | seat1:20, seat3:6 | The help page planned for round 13 will explain the notices, which takes away part of the need. The three urgency levels are needed for the all is well line and come with it. |
| 25 | A simple view for the family (`family-view`) | later | M | seat1:18, seat2:12 | The house picture and the all is well line give most of it in round 13. The buttons wait for the thermostat and hot water wishes. |
| 26 | Today is different, or guests (`one-day`) | later | M | seat2:10, seat2:11, seat3:15 | It uses the same timed wish as the thermostat and hot water by a time. Build it when those two exist, and it is small. |
| 27 | Compare with last winter (`last-winter`) | later | M | seat2:15, seat3:18 | Two seats had it. The honest saving comes first, and most homes have no earlier winter to compare with yet. Start storing the month's outdoor temperature early. |
| 28 | A first page when setup ends (`first-hour`) | later | M | seat1:13 | One claim behind it did not hold: the plan does not wait half an hour to start. What is left is useful, but the card and the help page are changing now. |
| 29 | One settings page for everyday life (`everyday-page`) | later | L | seat1:10 | It moves almost every page, and many settings pages are being changed in this round. Several of the eight choices do not exist yet. |
| 30 | Respect a change made by hand (`hand-change`) | later | L | seat3:8 | The pause button answers most of the need with far less that can go wrong. See if it is still missed. |
| 31 | A power limit others can set (`power-limit`) | later | M | seat3:17 | No outside user has asked for it in what the seats read. It is also the best first step for two pumps on one fuse. |
| 32 | The plan as a calendar (`plan-calendar`) | later | S | seat3:14 | Cheap, and touches nothing that heats. It is one more entry to look after, and only some homes gain. |
| 33 | Reinstall without starting over (`keep-learning`) | later | M | seat1:16 | Rare, and a full Home Assistant restore already keeps everything. The question at setup is the better half. |
| 34 | A recipe for each make of pump (`pump-recipes`) | later | M | seat1:12 | A user has offered one full example in issue 4243. Start with a form and that example, and let users add theirs. |
| 35 | Two heat pumps on one fuse (`two-pumps`) | later | L | seat1:22, seat3:22 | Two seats had it, but few homes are concerned. The power limit that others can set gives half of it for less. |
| 36 | Hot water as an ordinary device (`hot-water-device`) | later | M | seat2:17 | Neat but no new ability, and it adds an entry while another card wants fewer. Decide both together. |
| 37 | A yearly check in autumn (`autumn-check`) | later | S | seat2:14, seat2:21 | Small and harmless. It is only useful next autumn, so there is no hurry. |
| 38 | Prove the saving with test weeks (`proof-test`) | no | L | seat3:19 | Much work for few, and one home gives a wide range. The honest saving meets the same doubt; the pause button lets anyone compare by hand. |
| 39 | Is this for my house? (`fit-check`) | no | M | seat1:11 | The money part cannot be promised while the saving itself is being corrected. A short list of who it suits, in the guide, gives most of the use. |
| 40 | Ask the house by voice (`voice`) | no | M | seat1:21 | Few homes and lasting upkeep. When the all is well line exists as a sensor, it can be read aloud without any of this. |
| 41 | Know about a home battery (`home-battery`) | no | L | seat3:21 | Large, uncertain, and no outside user has asked for it in what the seats read. A second planner's rules would have to be guessed. |

## How many fit in round 13

The round has 60 groups, 18 of them large (16 L, 2 XL). This is a judgement from what each card touches; no closing date was calculated.

- **Little effect on the close (6):** safe-if-stopped, phone-messages, cold-alarm, typed-prices, pause, calm-releases. They stay away from the solver and the house model. cold-alarm waits for phone-messages.
- **Inside work that is already planned (2):** all-well and still-learning belong in the house picture for the card (R13-CARD-HOUSE). As groups of their own they would queue for the same file.
- **Can move the close (2):** honest-saving, and most of all thermostat. The thermostat changes how firmly a wish is held in the solver, the same place as R12-SEAM-solver-objective, and moves stored test plans. Start its design first.

All ten yes cards make about eight new groups, one of them large. If the date must hold, let still-learning wait first, then typed-prices, then cold-alarm. If the thermostat does not fit, give it a text now that says it does not steer the plan, and build it first in the next round.

Order: honest-saving before or with thermostat; phone-messages before cold-alarm; the timed wish of the thermostat is built once and used again by hot-water-by, one-day and feel-buttons.

## What the own runs showed

Test house, one day, hourly winter prices, start at 21 degrees. 'Wish' is the daytime comfort setting.

| Day | Lowest | Wish | Firmness | Daytime mean | Plan cost | Comparison | Promised saving |
|---|---|---|---|---|---|---|---|
| Cold | 19 | 21 | 5 | 20.10 | 52.3 | 124.9 | 57.3 |
| Cold | 19 | 23 | 5 | 20.05 | 50.6 | 150.8 | 78.5 |
| Cold | 19 | 23 | 20 | 20.25 | 63.4 | 150.8 | 72.4 |
| Cold | 20.5 | 21 | 5 | 20.72 | 69.0 | 124.9 | 51.8 |
| Mild | 19 | 21 | 5 | 20.59 | 26.2 | 66.9 | 33.4 |
| Mild | 19 | 23 | 5 | 20.76 | 26.9 | 88.5 | 54.3 |
| Mild | 19 | 23 | 20 | 20.88 | 29.4 | 88.5 | 52.5 |
| Mild | 20.5 | 21 | 5 | 20.99 | 31.5 | 66.9 | 31.2 |

- With the lowest temperature at 17, a thermostat at 21 and at 23 gave the same plan to the last digit.
- Raising the wish by two degrees moved the room by -0.05 to +0.17 degrees. Raising the lowest temperature by 1.5 moved it by 0.4 to 0.6. The seats' claim holds, and joining the thermostat to the comfort setting is not enough by itself.
- These are single planned days, not a season. A house with more spare power can answer more strongly.

## Failure cases for what controls the pump

| Card | If Home Assistant is down | Other cases to design for |
|---|---|---|
| safe-if-stopped | the reason for the card: the off order runs out by itself | normal restart, owner's own off, minimum rest of the compressor, lost network, relay without a timer |
| thermostat, one-day, feel-buttons, cold-spell | the pump keeps its last order, as today; the wish's end is stored and kept at restart | highest temperature, fuse, quiet hours, two wishes at once, old value at the update |
| pause | the pump is already on its own, so nothing worse happens | end time passes while down, frost protection during the pause |
| hot-water-by | the pump's own hot water rules | highest tank temperature, hygiene heating, a wish that cannot be met |
| trial-first | nothing is controlled | every order must be stopped, frost protection must be stated in or out |
| hand-change | the changed value stays | a pump that changes values by itself |
| coming-home | the house stays at away temperature | wrong phone position, no answer |
| power-limit, two-pumps | last limit must run out | stuck at zero, other plan old or failed |

## Where each of the 65 ideas went

| Idea | Its title | Card (rank) | Note |
|---|---|---|---|
| seat1:1 | Turning the thermostat up makes the house warmer | thermostat (1) |  |
| seat1:2 | Say how warm the house will be, in degrees | all-well (6) | with its own temperature scale; joins the planned house picture |
| seat1:3 | Watch first, then hand over: a trial that touches nothing | trial-first (11) |  |
| seat1:4 | Accept the prices people already have | typed-prices (7), price-sources (12) | split: typed prices, and reading price sources |
| seat1:5 | Tell a new user what is still a guess | still-learning (9) |  |
| seat1:6 | One calm release a month | calm-releases (10) |  |
| seat1:7 | 'I am cold' and 'It is too warm' | feel-buttons (18) |  |
| seat1:8 | Show where a saving comes from | honest-saving (3) |  |
| seat1:9 | A weekly message in plain words | phone-messages (4) | the weekly summary is an option of the card |
| seat1:10 | One settings page for everyday life | everyday-page (29) |  |
| seat1:11 | 'Is this for my house?' before installing | fit-check (39) |  |
| seat1:12 | A recipe for your make of heat pump | pump-recipes (34) |  |
| seat1:13 | Ready when setup ends: a first page and three next steps | first-hour (28) | corrected: the first plan is started right after setup, not up to 30 minutes later |
| seat1:14 | Hot water by a certain time, once | hot-water-by (13) |  |
| seat1:15 | Undo for settings | settings-diary (23) |  |
| seat1:16 | Move or reinstall without starting over | keep-learning (33) |  |
| seat1:17 | Replace the score with two plain answers | all-well (6) | the option to move the score |
| seat1:18 | A small card for the rest of the family | family-view (25) | beyond the planned house picture |
| seat1:19 | Everyday words on the front | plain-words (15) | mostly folded into the planned text work; the word check is what goes beyond |
| seat1:20 | Fewer notices, each with a button | fewer-notices (24) | mostly folded into the planned help page; grouping goes beyond, urgency goes to all-well |
| seat1:21 | Ask the house by voice | voice (40) |  |
| seat1:22 | Two heat pumps that know of each other | two-pumps (35) |  |
| seat2:1 | The thermostat does what people think it does | thermostat (1) |  |
| seat2:2 | A warning when the house is really getting cold, or the pump does not do its job | cold-alarm (5) |  |
| seat2:3 | One sentence that says whether all is well | all-well (6) | beyond the planned house picture |
| seat2:4 | Messages to the phone, chosen in the settings | phone-messages (4) |  |
| seat2:5 | Hot water by a certain time, and a boost that says when it is ready | hot-water-by (13) |  |
| seat2:6 | Coming home to a warm house, without having to remember | coming-home (22) |  |
| seat2:7 | A day's notice before a cold spell | cold-spell (17) |  |
| seat2:8 | One question instead of many knobs: how warm, and how much to save | comfort-choice (16) |  |
| seat2:9 | When a sensor is renamed or replaced: a ready answer, one press | sensor-replaced (21) | corrected: an event is already sent when a sensor goes silent; only the notice with a remedy is missing |
| seat2:10 | 'Guests' as a switch, from Friday to Sunday | one-day (26) |  |
| seat2:11 | 'Today is different': one evening or one morning only | one-day (26) |  |
| seat2:12 | A card for the family and one for the enthusiast | family-view (25) | beyond the planned house picture |
| seat2:13 | The first weeks, told as a story | still-learning (9) |  |
| seat2:14 | Summer: the card says that the heating rests | all-well (6), autumn-check (37) | split: the summer sentence, and the autumn check |
| seat2:15 | A month's result one can understand, compared with last year | last-winter (27) |  |
| seat2:16 | 'Too cold' and 'Too warm' buttons | feel-buttons (18) |  |
| seat2:17 | Hot water as an ordinary water heater in Home Assistant | plain-words (15), hot-water-device (36) | split: the device, and the words |
| seat2:18 | Show fifteen things, not eighty-four | fewer-entries (14) |  |
| seat2:19 | If the expert is not at home: hand the heating back in one press | pause (8) |  |
| seat2:20 | After a power cut: what happened and when it is warm again | cold-alarm (5) | becomes the after-a-stop part of the alarm; a careful restart after an outage exists as a setting |
| seat2:21 | The yearly look at the pump | autumn-check (37) |  |
| seat3:1 | The house stays warm even if Home Assistant stops | safe-if-stopped (2) |  |
| seat3:2 | A savings figure that says where the money came from | honest-saving (3) | corrected: the open month is already marked estimated, and the guide names the 21 degrees of the comparison |
| seat3:3 | Messages on the phone without building anything | phone-messages (4) |  |
| seat3:4 | Pause until a time you choose | pause (8) |  |
| seat3:5 | Works with a fixed or day-and-night price, typed in by hand | typed-prices (7) |  |
| seat3:6 | One line that says whether the house is fine | all-well (6), fewer-notices (24) | split: the line, and urgency of notices |
| seat3:7 | A trial period before it touches the pump | trial-first (11) |  |
| seat3:8 | A change made by hand is respected for a while | hand-change (30) | the pause button covers most of the need |
| seat3:9 | Look back at any day and see what happened | look-back (20) | recording the reasons is decided; only the reading place is new |
| seat3:10 | Understands the usual price sources as they are | price-sources (12) |  |
| seat3:11 | 'Too cold' and 'too warm' buttons | feel-buttons (18) |  |
| seat3:12 | Shows what the electric backup heater costs, and stops it when it was not needed | backup-heater (19) | the part that stops the heater is dropped: it may be the only heat on the coldest day |
| seat3:13 | A diary of what was changed, what it did, and a way back | settings-diary (23) | the part that tells the effect of each change is not recommended |
| seat3:14 | The plan as an ordinary calendar | plan-calendar (32) |  |
| seat3:15 | One-off wishes: 'hot bath Saturday at 10', 'warm by 17 today' | hot-water-by (13), one-day (26) | split: hot water by a time, and the one-day wish |
| seat3:16 | Twelve sensors to begin with, the rest on request | fewer-entries (14) |  |
| seat3:17 | One power limit that others in the house can set | power-limit (31) |  |
| seat3:18 | Is this winter really cheaper than the last one? | last-winter (27) |  |
| seat3:19 | Prove it: some days with, some days without | proof-test (38) |  |
| seat3:20 | Choose comfort by its result, not by seven sliders | comfort-choice (16) |  |
| seat3:21 | Knows that there is a home battery | home-battery (41) |  |
| seat3:22 | Two heat pumps that share one fuse | two-pumps (35) |  |

## Already decided for round 13

- House picture on the card, planner input R13-CARD-HOUSE: takes all-well and still-learning. family-view keeps what goes beyond.
- Help page, R13-HELP-PAGE, whose design explains why the house is cold, costly or still and covers notices: takes the explaining part of fewer-notices.
- Text work, R12-TEXT-product-strings and R12-TEXT-card: takes the corrections in plain-words.
- Recording why: decided, by the brief for this job; no group of that name was found in the roster, so the planner should see that it has one. look-back only adds the reading place.
- Many zones, circulation pump and slow computers: no idea is about these alone. Cards that act per room must follow the zone model.

## Defects the seats listed

Paths are under custom_components/heatpump_optimizer unless they begin with README, docs, tests or blueprints.

### Real

1. **New, found while judging: asking for more warmth raises the promised saving although the room stays the same.** The comparison thermostat holds the wish and the plan does not. See the table above: 57 to 79 and 33 to 54. To see it: solve the test house's day with daytime comfort 21 and 23 and compare the saving and the mean room temperature. Belongs with honest-saving.
2. The thermostat does not steer the plan (seats 1 and 2). It is documented, so it is a design fault rather than a slip. Solve with target 21 and 23. Card: thermostat.
3. With one flat price, heating is explained as 'cheap price' (seat 3). optimizer.py, the reason ranking near line 2252: the comparison lacks the test for equal prices that the line above it has. At a flat 1.50, 46 steps were called cheap.
4. README line 95 says the score covers envelope, machine and operation; the overall number averages only machine and operation (seat 1). coordinator.py near line 2461.
5. Hot water starts ticked in quick setup and unticked in the full wizard (seat 1). quick_setup.py line 118 against config_flow.py line 3329. Each guide text is right for its own route.
6. On a 390 pixel phone the closing cross falls on a line of its own under the tabs (seat 1). Open any page of the opened card.
7. In the chart 'now', the present temperature and the lane name 'Hot water' lie on top of lines and the first run (seats 1 and 3). Open the plan page with the demo plan.
8. On a 390 pixel phone the row of chart choices is cut at the right edge, and the setup drawing is wider than the page, so '47.' is cut (seat 3). Whether both can be scrolled sideways was not tried.
9. The first-start and stopped messages break technical names in the middle (seat 3). Card at 390 pixels with the plan sensors unavailable. all-well replaces these texts.
10. The advisor's 'Fuse size' line repeats the same route twice (seat 1). Card text advisor.step_grid. It names two different settings on one page, so it is clumsy rather than wrong.
11. 'Above the floor' does not say which temperature the floor is (seat 2). Card text why.sub_coasting and the notification template.
12. The plan cost on the front and the 'saved plan' figure under Today's slots differ, 31.46 against 33.01 (seat 3). Not only demo data: the second is priced again with one typical power per run (costDelta in the card), so real homes will differ too. It is marked estimated, but both read as the cost of the same plan.

### Works as written, but worth knowing

13. A message during the template's quiet hours is dropped and not sent later (seat 2). The template says so itself, and each event is sent once. phone-messages must do better.
14. Chart text goes down to 8 pixels on a phone (seat 2). 8 is the lower limit set in the card.

### Not a product defect

15. 41.6 kWh and 31.46 against 41.1 kWh and 30.64 (seats 1 and 3): the second pair is typed by hand in tests/card_browser.mjs, NARRATIVE_ITEMS, lines 387 to 393, beside a calculated plan. Only the demo data disagree.

### Not settled

16. README line 288 names ENTSO-E as a price sensor with raw_today and raw_tomorrow (seat 3). The names the reader accepts are confirmed; what that integration publishes was not checked. typed-prices or price-sources should check it.

## Security and privacy

There is one point for the owner. It is not described here.
