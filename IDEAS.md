# Ideas for round 13: from the new user's side

Written after reading the README and the guides, going through every setup and options text, opening every tab of the card with the repository's demo data (wide and phone, light and dark), running simulated houses for two to four days, and reading all issues by outside users. Seen at main after v12.0.0. The setup was read as texts and pictures, not clicked through in a running Home Assistant. Temperatures come from simulated houses, not real ones. Sums in kr inside quoted example messages are made up.

The common thread: the product explains its plan in money and in its own terms. A newcomer asks three other things first: will we be cold, what will it do to my pump, and can I believe the number?

## Order, by worth against effort

| Rank | Idea | Size |
|---|---|---|
| 1 | Turning the thermostat up makes the house warmer | M |
| 2 | Say how warm the house will be, in degrees | S |
| 3 | Watch first, then hand over: a trial that touches nothing | M |
| 4 | Accept the prices people already have | M |
| 5 | Tell a new user what is still a guess | S |
| 6 | One calm release a month | S |
| 7 | 'I am cold' and 'It is too warm' | M |
| 8 | Show where a saving comes from | M |
| 9 | A weekly message in plain words | M |
| 10 | One settings page for everyday life | L |
| 11 | 'Is this for my house?' before installing | M |
| 12 | A recipe for your make of heat pump | M |
| 13 | Ready when setup ends: a first page and three next steps | M |
| 14 | Hot water by a certain time, once | M |
| 15 | Undo for settings | M |
| 16 | Move or reinstall without starting over | M |
| 17 | Replace the score with two plain answers | S |
| 18 | A small card for the rest of the family | S |
| 19 | Everyday words on the front | S |
| 20 | Fewer notices, each with a button | M |
| 21 | Ask the house by voice | M |
| 22 | Two heat pumps that know of each other | L |

## If only three could be built

1. **Turning the thermostat up makes the house warmer.** The best known control in the house has no visible effect today.
2. **Say how warm the house will be, in degrees.** Small, and it answers the first question of everyone.
3. **Watch first, then hand over.** It takes the fear out of the first day, and its summary is the best argument for staying.

Number 4, prices, is next: it decides who can start at all. If reaching more people matters more than keeping them, put it in place of number 2.

## 1. Turning the thermostat up makes the house warmer

- **Today:** The integration gives the house a thermostat. Turning it up by a degree or more stores the new number, but the plan does not aim at it: it aims at two other settings, a daytime and a night-time comfort temperature, on an options page. The help text says so, but nobody standing in a cold hall reads help text.
- **Instead:** Turning the thermostat moves what the plan aims at, for the part of the day you are in, and the thermostat answers at once in words: 'Warming to 21.5, there by about 16:00, about 3 kr extra'. A choice says whether it lasts until tonight or for good.
- **Who gains, how often:** Everyone in the house, on every cold or warm day. It is the one control people already know.
- **Worth:** Comfort and trust. A thermostat that seems to do nothing is a common reason to throw a system out.
- **What shows the need:** The setup text for Target indoor temperature says the plan itself aims for the comfort temperatures. In a simulated house (varying winter prices, mild weather, two days, coldest limit 19): thermostat target 21 gave a daytime average of 20.5; target 22.5 gave 20.5 as well. Even raising the daytime comfort setting itself to 22.5 only gave 20.6. What did move the room was the strictness setting (20 instead of 5: 20.7, coldest 19.3 instead of 19.0) and, in other runs, the coldest limit.
- **Which installations:** All that show the thermostat, whatever heats the rooms. With several zones each zone's thermostat should do the same. Without an indoor sensor the answer must say it is an estimate.
- **Size:** M
- **Touches:** The thermostat entity, the comfort settings, how firmly the plan holds them, and the texts.
- **Main risk:** The plan costs more when people ask for more warmth. That is what they asked for, but the price must be shown. Existing automations that write the thermostat would begin to have an effect, so it needs a note at the update.
- **What would show it worked:** In the simulated houses, one degree up gives close to one degree more within a day when the pump has the power; today it gives none.
- **Needs AI:** No. It is a rule.

## 2. Say how warm the house will be, in degrees

- **Today:** The card shows the temperature now, the cost, a saving and a score. The coming house temperature is a thin green line on a scale from -20 to 60 °C that it shares with the water tank and the outdoor air, so a fall of three degrees looks flat. Your own limits are not drawn.
- **Instead:** One line at the top: 'Next 24 hours: 19.2 to 21.1 °C, coolest at 06:30. Hot water ready at 06:00 and 17:00.' The house gets its own temperature scale, with your comfort range as a shaded band.
- **Who gains, how often:** Everyone who looks at the card, daily. Most of all a new user deciding whether to let it run.
- **Worth:** Trust and comfort: the first question is 'will we be cold?', and today the card answers with money.
- **What shows the need:** Screenshots shots/plan-tab-wide.png and shots/phone-card-and-tabs.png: in the demo plan the house cools from 20.9 to 16.9 degrees over the day and the line looks nearly level. No entity states the lowest expected temperature. In simulated cold weather with the shipped limits the daytime average was 20.0 with 21 asked for, and nothing on the card would say so.
- **Which installations:** All. One line per zone where there are several, or only the coolest one. The hot water part appears only with a tank.
- **Size:** S
- **Touches:** The card's top part and chart. The figures are already in the plan.
- **Main risk:** The forecast can be wrong in the first weeks, so it needs the 'still learning' wording of idea 5.
- **What would show it worked:** Shown the card for ten seconds, a person can say how cold it will get and when.
- **Needs AI:** No. The lowest and highest number in a list.

## 3. Watch first, then hand over: a trial that touches nothing

- **Today:** If you pick the on/off switch during setup, the first plan acts on the pump, on the day when the model knows least about the house. The careful way is to leave the switch empty and later find the right page. Turning the optimizer off instead takes the plan away, so there is nothing to look at.
- **Instead:** Setup ends with 'Watch first (recommended)' or 'Start controlling now'. While watching, it plans, learns and keeps a list of what it would have done, but writes nothing. After about a week it shows: 'I would have paused the pump 9 times, saved about 40 kr, and the house would have stayed above 19.4.' One button hands over the pump, the same button takes it back.
- **Who gains, how often:** Every new user once, and every user after a new pump, a changed setup or a large update.
- **Worth:** Trust, and safety for the house. It takes the fear out of the first day.
- **What shows the need:** The setup text promises control at once ('used to turn the heat pump off during expensive hours'). The compressor speed and the pump-mode control already have an observe step; the ordinary switch and the heat curve do not. Predbat, a comparable planner for home batteries, starts in a monitor mode and has a read-only switch that beats every other setting (its public documentation).
- **Which installations:** All with any kind of control: switch, heat curve, set-point or compressor speed. For those with none it changes only the wording. Default for existing installations: as today.
- **Size:** M
- **Touches:** One gate in front of everything written to the pump, the end of the setup, the card's status line, and the week's summary.
- **Main risk:** Protective actions the integration does today, such as frost hold, must be clearly in or out of the trial. What it 'would have' saved is a calculation and must be labelled so.
- **What would show it worked:** During a trial week no command reaches the pump in any test house, and the summary matches a replay of the same week.
- **Needs AI:** No. 

## 4. Accept the prices people already have

- **Today:** Prices must come from Tibber or from a sensor that carries a full list of today's and tomorrow's prices. Home Assistant's own Nord Pool integration hands out its list only on request, not on a sensor. Somebody with a fixed price, or a cheap night rate, cannot finish the setup at all. The picker lists every sensor in the house and refuses the wrong ones afterwards.
- **Instead:** The first screen asks 'How do you pay for electricity?': Tibber; Nord Pool in Home Assistant (found by itself); another price sensor (only the ones that work are listed); day and night rates that I type in; one fixed price. With a fixed price it explains what is left to gain: warmer hours of the day, hot water, own solar power and power peaks.
- **Who gains, how often:** Everybody at the first screen. It decides whether they get in.
- **Worth:** Reach, and the half hour or the evening lost on building a template sensor.
- **What shows the need:** The first setup screen offers two sources; the error text says 'That sensor publishes no price series'. The code reads four attribute names and has no request to the Nord Pool integration. Home Assistant's documentation describes an action that returns the prices for a date.
- **Which installations:** All. It adds ways in and changes none of the present ones.
- **Size:** M
- **Touches:** The first setup pages and the price reader.
- **Main risk:** Each source has its own rules for tomorrow's prices, taxes and quarter hours, so each needs a recorded example to test against. Start with the official Nord Pool integration and typed-in rates.
- **What would show it worked:** A fresh Home Assistant with only the official Nord Pool integration, and one with only a typed day and night rate, both reach a first plan with no template.
- **Needs AI:** No. 

## 5. Tell a new user what is still a guess

- **Today:** From the first hour the card shows a saving to two decimals and a cost for the day. That the house is still a guess stands on the fifth tab, spread over several bars, in words such as 'solar gain: 6 of about 30 samples'.
- **Instead:** One line on the card in the first weeks: 'Day 4. Still getting to know your house; about 10 days left. Figures are rounded until then.' Savings are shown as 'about 10 kr' or a range. The line disappears when learning is done, with a short 'I know your house now: it loses about 140 W per degree'. If something blocks learning it says what: 'needs an indoor sensor'.
- **Who gains, how often:** Every new user, daily for two to four weeks, and again after a reset or a new pump.
- **Worth:** Trust: early errors are forgiven when they were announced. It also gives a reason to wait before removing it.
- **What shows the need:** In shots/phone-card-and-tabs.png the second picture is the card without its savings figures: nothing says the installation is new. The first shows '12.34 SEK (8%)' with no sign of how sure it is. The Health tab already has the counts and an expected number of days.
- **Which installations:** All. The counts differ with the sensors present, and an installation that can never learn a figure must say so instead of counting forever.
- **Size:** S
- **Touches:** The card, using figures that are already published.
- **Main risk:** A promised number of days that slips is worse than none. Say 'about' and give weeks when unsure.
- **What would show it worked:** New users in the trial can answer 'are these figures final?' correctly. The date named on day 3 is right within a few days in the simulated houses.
- **Needs AI:** No. 

## 6. One calm release a month

- **Today:** In December 2026 there were 58 releases. Each one shows an update notice in Home Assistant, and each needs a restart of the whole home. None is marked as a trial version. The notes are written for people who follow every step.
- **Instead:** One release a month for everybody, tested in use for a week before, with notes that begin 'What you will notice' in at most five lines. In between, trial versions for those who want them, marked as such so the others are not offered them. Urgent repairs go out at any time.
- **Who gains, how often:** Everyone, about twice a day at December's pace.
- **Worth:** Time, and trust: a stream of updates to a thing that runs the heating reads as 'not finished'.
- **What shows the need:** The public release list: v10.1.13 to v12.0.0 between 1 and 31 December, all marked as normal releases. The newest notes open with a combi tank checklist that most users must read just to learn that it does not concern them.
- **Which installations:** All. The notes can be grouped by what you have (tank, wood, zones) so each reader finds their part.
- **Size:** S
- **Touches:** The release routine and the first lines of the notes. Nothing in the product.
- **Main risk:** Fixes reach people later. An 'urgent' path must stay easy. The trial group must be large enough to find anything.
- **What would show it worked:** Normal releases per month fall to one to three. The share of installations on the newest one rises where that can be seen.
- **Needs AI:** No. Writing the five lines can be done with or without it.

## 7. 'I am cold' and 'It is too warm'

- **Today:** To get warmer you must know the difference between target, daytime comfort, coldest acceptable and a strictness from 1 to 20, or start a two-hour boost. The rest of the family asks the one who installed it.
- **Instead:** Two buttons on the card, usable by anyone in the house and from a wall switch. A press helps now, for a few hours, and is remembered. After several presses at the same time of day it asks once: 'You were cold on three mornings. Start the day at 05:30 instead of 07:00? About 25 kr a month.' Yes or no.
- **Who gains, how often:** Everybody in the house, a few times a week at first, then seldom.
- **Worth:** Comfort, and peace at home. It replaces the hardest part of the settings with something people can judge.
- **What shows the need:** Four temperature settings and the strictness lie on two pages; the learning from thermostat changes is off by default. In simulation the obvious settings moved the room by 0.1 degree or less (idea 1), so people cannot find the right one by trying.
- **Which installations:** All. With several zones the button belongs to a room. Without an indoor sensor the press is the best information there is.
- **Size:** M
- **Touches:** The card, two buttons and a small memory of presses. Uses the existing boost and price-of-a-degree calculation.
- **Main risk:** Two people pressing opposite buttons. Rule: the latest wins for now, and only a clear pattern leads to a question. It never changes a lasting setting unasked.
- **What would show it worked:** Fewer manual setting changes and boosts in week four than in week one in the trial homes that choose to report it.
- **Needs AI:** No. Counting presses per time of day is enough.

## 8. Show where a saving comes from

- **Today:** The card says '12.34 SEK (8%) vs. unoptimized heating'. Part of that can come from cooler rooms and not from cheaper hours. The savings page is a table with four numbers a month and no word about warmth.
- **Instead:** The saving is split: 'cheaper hours 7 kr, hot water only when needed 3 kr, cooler rooms 2 kr'. Next to it: 'Your home was within your range 97 % of the time; coolest 19.1.' A line says whether the power was measured or calculated.
- **Who gains, how often:** The person who pays, monthly; and every newcomer who doubts the number.
- **Worth:** Trust and better choices. If most of the saving is from cooler rooms, a person can decide whether that is worth it.
- **What shows the need:** Simulated plan with the same price in every hour, where nothing can be gained by moving heat: it still promised a saving of 4 % with a coldest limit of 19 and 10 % with 17. The extra came with cooler rooms (planned average 20.1 against 19.4). shots/wide-card-and-tabs.png shows the present savings page.
- **Which installations:** All. Parts that do not apply (hot water, solar, wood) are left out.
- **Size:** M
- **Touches:** The savings calculation, which has to be run once more with the room held as warm as in the comparison, the savings page and the monthly message.
- **Main risk:** The number shown as 'saved by clever timing' will be smaller than today's. That is the point, and it must be explained once.
- **What would show it worked:** With a flat price the 'cheaper hours' part is zero in every test house, and the parts add up to the whole.
- **Needs AI:** No. 

## 9. A weekly message in plain words

- **Today:** Nothing is sent by itself. Messages exist for trouble and once a month for the bill, and only for those who import a ready-made automation and fill it in. In the first month a new user hears nothing.
- **Instead:** The setup asks 'Shall I tell you how it goes?' and lets you pick a phone. During the first two weeks a short message every third day, then weekly: 'This week: 41 kr for heating, about 9 kr less than usual. 19.8 to 21.4 degrees. Hot water was ready every time. I am still learning how much the sun helps.' Trouble uses the same phone.
- **Who gains, how often:** The household, weekly. It reaches those who never open the card.
- **Worth:** Trust, and time: silence is read as 'is it even doing anything?'
- **What shows the need:** docs/automations.md and the blueprint list: five events, none weekly, all requiring an automation. The setup never asks for a phone.
- **Which installations:** All. Lines appear only for what the house has.
- **Size:** M
- **Touches:** One setup question, one options page, and the sentences the integration already writes about its plan, turned to the past.
- **Main risk:** Being a nuisance. Off with one tap, at most one a week after the start, nothing at night.
- **What would show it worked:** Most of those who said yes still have it on after two months, among those who tell.
- **Needs AI:** No. Fixed sentences with numbers in them.

## 10. One settings page for everyday life

- **Today:** Behind Configure there are 43 pages with up to about 430 fields; the largest page alone can hold 65. A search helps if you know the word. The everyday things (how warm, when hot water, how eager to save, away) are spread over several pages between expert values.
- **Instead:** Configure opens on 'Everyday': warm by day, cool by night, hot water times, 'save more or stay closer to my temperature', away, messages. About eight fields, each with its effect ('about 60 kr a month less, up to 1 degree cooler'). Everything else is behind 'My system' and 'Expert', and pages about things you do not have (wood, solar, second heat source, zones) are one line: 'Do you have ...?'
- **Who gains, how often:** Everyone who changes something: often in the first two weeks, then a few times a year.
- **Worth:** Time, and fewer wrong settings.
- **What shows the need:** Counted from the setup texts. An outside user in #4244 found it slow to find a setting and suggested a search; the search came in v10.4.5, but the number of fields has kept its size.
- **Which installations:** All. No setting is removed, so special installations keep every option.
- **Size:** L
- **Touches:** The order of the options pages and their texts. No change in how anything works.
- **Main risk:** People and guides that know the present order. Keep the search and name the old places for a few releases.
- **What would show it worked:** Five common tasks (warmer mornings, later hot water, ...) done by newcomers without help, in under a minute each.
- **Needs AI:** No. 

## 11. 'Is this for my house?' before installing

- **Today:** To find out whether it fits, a person reads a README of about 1,200 lines or a table with 19 features and 9 kinds of equipment. What it might save is not said anywhere before installation.
- **Instead:** A page with six questions: country and kind of electricity price, kind of house and size, floor heating or radiators, hot water tank, how your pump can be controlled from Home Assistant. The answer: 'Fits. You could control it with the on/off switch. Houses like yours gain most from hot water timing, roughly 300 to 900 kr a year. You still need: an indoor thermometer.' Or honestly: 'Little to gain with a fixed price and no tank.'
- **Who gains, how often:** Everybody who hears of it, once.
- **Worth:** Time for those it does not suit; confidence for those it does.
- **What shows the need:** README.md and the table in docs/setup.md. The product page shows pictures and features and has no calculator.
- **Which installations:** All kinds, including the honest 'no' for those it cannot help.
- **Size:** M
- **Touches:** The product page only. The ranges come from running the existing test houses once per release, not from the reader's data; nothing leaves the browser.
- **Main risk:** Promising too much. Show ranges from simulation and say so.
- **What would show it worked:** People's own first full month falls within the range they were given, for those who report it. Fewer questions of the kind 'does it work with ...'.
- **Needs AI:** No. A table made from simulated houses.

## 12. A recipe for your make of heat pump

- **Today:** There is no list of pumps known to work. Each owner works out alone which of the pump's 50 entities belongs in which field, what to switch off on the pump itself, and what is left out.
- **Instead:** Pages by make and by the way it is connected: 'These six entities go here. On the pump, turn off its own price or night programme. This works, this does not. Tried by 3 people, last in December.' The setup recognises the device and offers its recipe.
- **Who gains, how often:** Every new user once, and everyone who changes pump or connection.
- **Worth:** Hours of trying, and wrong entries that give bad plans for weeks.
- **What shows the need:** #4243 is an outside user's complete mapping of one pump with a request to have it documented. #3616: one wrongly chosen water sensor led to plans with no heating. #3289: how the pump's lowest power was handled depended on which fields were filled in. Only two makes are mentioned in the heat curve guide.
- **Which installations:** All makes; one that is missing gets the general recipe as today. Also for other heat sources with their own control.
- **Size:** M
- **Touches:** A folder of small pages with one fixed form, a form for sending in a new one, and a link from the setup's device page.
- **Main risk:** Recipes grow old. Each shows when and by how many it was last tried.
- **What would show it worked:** Questions about which entity goes where become rare; ten makes covered within half a year.
- **Needs AI:** No. The present optional assistant can read the same pages, but nothing depends on it.

## 13. Ready when setup ends: a first page and three next steps

- **Today:** After the last setup screen nothing happens that you can see. You must edit a dashboard, sometimes reload the browser fully, find the card in a list and add it. Up to 30 minutes later there is a plan. A checklist exists, at the bottom of the fifth tab.
- **Instead:** The last screen says what comes next and when: 'First plan in about 2 minutes.' Then it offers a ready dashboard page with the card. A welcome box on the card holds three steps: check that these readings are right, choose who gets messages, see your first plan. It goes away when done.
- **Who gains, how often:** Every new user, in the first hour.
- **Worth:** Time, and the feeling that it works. The first hour is when most things are given up.
- **What shows the need:** docs/dashboard-card.md, Installation; README 'Your first week'. shots/health-tab-phone-dark.png shows how far down the checklist lies on a phone.
- **Which installations:** All. The three steps depend on what was chosen in the setup.
- **Size:** M
- **Touches:** The end of the setup, the moment of the first plan, and a box in the card.
- **Main risk:** Never change a dashboard the user made without asking. Offer a new page and take no for an answer.
- **What would show it worked:** From the last setup screen to a visible plan in under five minutes and three clicks on a clean Home Assistant.
- **Needs AI:** No. 

## 14. Hot water by a certain time, once

- **Today:** Hot water follows fixed weekly times. For a bath tonight or guests on Saturday you change the weekly plan and must remember to change it back, or press a two-hour boost that starts now, whatever the price.
- **Instead:** A button 'Extra hot water': how much (a bath, two more showers, as much as possible) and by when. The plan picks the cheapest hours before that time, says what it costs, and forgets it afterwards. If it cannot be done in time it says so at once.
- **Who gains, how often:** Families and people with guests, perhaps weekly.
- **Worth:** Comfort, a few kronor each time, and no forgotten settings.
- **What shows the need:** #4242: an outside user asked for hot water 'by' a time; the answer was to write a very short weekly window. Boost starts at once and runs two hours unless extended.
- **Which installations:** All with a hot water tank or a combined tank the pump can heat; hidden for the others.
- **Size:** M
- **Touches:** The hot water plan already handles times of need; this adds one that lasts for one day, and a button on the card.
- **Main risk:** Asking for more than the tank holds. The answer then is the highest it can reach.
- **What would show it worked:** In simulated days the water is ready at the given time and it costs no more than a boost started by hand.
- **Needs AI:** No. 

## 15. Undo for settings

- **Today:** A settings change takes effect at once and leaves no trace. If the house is colder next week, nobody knows what was changed on Tuesday. All settings can be shown as text, but not put back.
- **Instead:** A list 'Recent changes': date, setting, from, to, and a button to put it back. Before saving, a line tells what will differ: 'about 0.5 degree cooler at night, 30 kr a month less'. A marker on the history chart shows when a change was made.
- **Who gains, how often:** Everyone who tries things, mostly in the first weeks; and anyone who helps somebody else.
- **Worth:** Courage to try, and quick recovery. Hours of guessing saved.
- **What shows the need:** The learned values can already be restored from weekly copies; the settings cannot. The 'All settings as text' page has no field to paste into.
- **Which installations:** All.
- **Size:** M
- **Touches:** A small stored list of changes, one options page, and the check that is already made when saving.
- **Main risk:** Putting back an old value that no longer fits the others. It must pass the same checks as any change.
- **What would show it worked:** Any change of the last 30 days can be put back in two clicks, and the plan is then the same as before.
- **Needs AI:** No. 

## 16. Move or reinstall without starting over

- **Today:** Remove the integration and add it again, or move to a new computer without a full restore, and weeks of learning are lost. The old files stay on the disk, but a new installation never reads them.
- **Instead:** When adding, it asks: 'I found what was learned in your former installation, last used 3 days ago. Use it?' And there is one file to save and load, with settings and learning together.
- **Who gains, how often:** Anyone who reinstalls to fix a problem, which new users often do, and all who change computer.
- **Worth:** Two to four weeks of poorer plans each time.
- **What shows the need:** README, Removal: the files are left behind and 'a re-added entry gets a new id and never reads them'.
- **Which installations:** All.
- **Size:** M
- **Touches:** Adding and removing, and the reading of the stored files, which already copes with older versions.
- **Main risk:** Taking over learning from another house or an exchanged pump. Ask about both, and leave out what does not fit. The saved file must not contain the price account's key.
- **What would show it worked:** After removing and adding again the next plan is the same as before the removal.
- **Needs AI:** No. 

## 17. Replace the score with two plain answers

- **Today:** The card gives the plan a grade out of 100. It is made from how well the pump works and how cheap the hours were. Whether the rooms are warm does not count, so a cold house can get full marks.
- **Instead:** The number goes away from the front. In its place: 'Warm enough: yes' (or 'No, 0.8 below your limit since 05:00') and 'Cheap hours: good'. The details of the grade stay on the Health tab for those who like them.
- **Who gains, how often:** Everybody who looks at the card.
- **Worth:** Trust. A top grade in a cold room does harm.
- **What shows the need:** #3616: score 100 of 100 while the plan held no heating and the rooms were well under the wanted temperature. The code averages two of its three parts and none is about warmth.
- **Which installations:** All. Without an indoor sensor the first answer reads 'expected'.
- **Size:** S
- **Touches:** The front of the card and one new line in the data behind it. The old sensor stays for those who use it.
- **Main risk:** Some like the number. It is still there, one tap away.
- **What would show it worked:** No simulated day with rooms below the limit shows a good sign on the front.
- **Needs AI:** No. 

## 18. A small card for the rest of the family

- **Today:** There is one large card with six figures, two folds, three charts and 28 buttons when opened. The process view is a card of its own, but it is for the technically curious.
- **Instead:** A second card of two lines for a phone or the tablet in the hall: '20.9 degrees, resting until 14:00 because power is expensive now', and buttons for a little warmer, extra hot water, and away. No charts, nothing that can break a setting.
- **Who gains, how often:** All who live there and did not install it, daily.
- **Worth:** Comfort and peace. The installer is asked less.
- **What shows the need:** shots/phone-card-and-tabs.png: on a phone the charts are too small to read and the reason for the present state is in a closed fold.
- **Which installations:** All. Buttons appear only for what the house has. It goes beyond the planned house picture, which is the large card's main view.
- **Size:** S
- **Touches:** A new small card built from parts that exist, best after ideas 1 and 14.
- **Main risk:** One more thing to keep in order. Keep it to two lines and three buttons for good.
- **What would show it worked:** Family members can say what the heating is doing without opening anything.
- **Needs AI:** No. 

## 19. Everyday words on the front

- **Today:** The front speaks the language of the maker: 'Heating space+DHW', 'Heat pump COP', 'Solved 12 min ago, 96 steps', 'sensors that would tighten the model', 'leaving the house warm past the horizon'.
- **Instead:** Fixed rules for all that is shown outside the expert pages: 'Heating rooms and water', 'Plan updated 12 minutes ago', 'warm for tomorrow morning'. A short word list decides, a check refuses the others on the front pages, and each language gets the same care.
- **Who gains, how often:** Every user, daily, in all six languages.
- **Worth:** Understanding, and fewer questions.
- **What shows the need:** All quotes are from the card with the demo data. #3643: an outside user asked for a simpler word in place of 'dearer'.
- **Which installations:** All.
- **Size:** S
- **Touches:** Texts in six languages, and the existing text checks. The planned text work corrects wrong or unclear strings; this adds a rule for which words may be used where.
- **Main risk:** Experts miss exact terms. They stay on the expert pages and in the names of the entities.
- **What would show it worked:** Five people who do not know the product explain every line on the front correctly.
- **Needs AI:** No. A list of words and a simple check. A native speaker for each language is better than a machine.

## 20. Fewer notices, each with a button

- **Today:** There are texts for about 90 different notices, several of them variants of the same trouble. Only three kinds can be put right from the notice itself; the others tell you which page to look for.
- **Instead:** Notices are gathered: one for a sensor that is wrong, one for hot water, one for a plan that cannot keep you warm. Each says what it means for the house ('you may get lukewarm water tomorrow'), how urgent it is, and has a button that opens the right choice or puts it right. Things that fix themselves within a day go only into the log.
- **Who gains, how often:** Users with trouble, most often in the first two weeks.
- **Worth:** Time and calm.
- **What shows the need:** Counted from the texts: 91 entries, 17 of them about disinfection alone. The README needs more than 60 lines to explain them.
- **Which installations:** All.
- **Size:** M
- **Touches:** The notices and their texts, and small repair dialogs. It goes well with the planned help page, which can hold the long explanations.
- **Main risk:** Hiding something that matters. Safety, frost and disinfection are never held back.
- **What would show it worked:** Notices per installation in the first two weeks of simulated setups fall by half, and most can be solved without leaving the dialog.
- **Needs AI:** No. 

## 21. Ask the house by voice

- **Today:** Home Assistant can be spoken to, but the integration has no answers of its own to give there.
- **Instead:** 'Why is the heating off?' 'Power is expensive until two. It is 20.8 degrees and will not go under 19.5.' And: 'Extra hot water by seven', 'I am cold'.
- **Who gains, how often:** Families with a voice assistant or who type to it, some times a week.
- **Worth:** Convenience, and help for those who do not like screens.
- **What shows the need:** No voice sentences or answers were found in the integration, while the sentences about the plan already exist in six languages.
- **Which installations:** Those who use Home Assistant's assistant; nothing changes for others.
- **Size:** M
- **Touches:** A handful of fixed sentences in six languages and the existing explanations. Best after ideas 1, 7 and 14.
- **Main risk:** Upkeep of sentences in six languages. Start with four questions.
- **What would show it worked:** The four questions are understood in all six languages in an automatic test.
- **Needs AI:** No. Fixed sentences are enough. Those who have an AI assistant could use the same answers.

## 22. Two heat pumps that know of each other

- **Today:** Two pumps mean two separate installations that do not know about one another. Both may choose the same cheap hour and create a power peak that a peak tariff charges for the whole month.
- **Instead:** The second one asks: 'Do they share an electricity meter? A house?' With a shared meter they agree on who runs first, and the card shows one sum for both.
- **Who gains, how often:** The few with two pumps, or a pump each for house and guest house; daily in winter.
- **Worth:** Money where peaks are charged: one extra peak can cost more than a week's saving. And no blown main fuse.
- **What shows the need:** An outside user in #3616 has two heat pumps. The documentation says a second pump gets a second installation; no link between them was found in the code.
- **Which installations:** Only those with two or more. A single one is untouched.
- **Size:** L
- **Touches:** The power limit in the plan, and an order between the installations. The first step can be small: the second plan counts the first one's planned power as used.
- **Main risk:** The two waiting for each other, or a cold house because the other had priority. The comfort limit always goes first.
- **What would show it worked:** In a simulated pair the shared peak falls and neither house gets colder than alone.
- **Needs AI:** No. 

## Defects seen on the way

Not proposals.

- On a phone the close cross of the opened card falls onto a line of its own under the tabs. See shots/health-tab-phone-dark.png (width 390).
- In the chart the words 'now' and the present temperature are printed on top of the lines at the left edge. See shots/plan-tab-wide.png.
- With the demo data the same card states two totals for the plan: 41.6 kWh and 31.46 SEK in the tiles, 41.1 kWh and 30.64 SEK in 'Plan by reason'. Open the card with the repository's demo plan. It may come from the demo data and needs a check.
- The Advisor's 'Fuse size' line gives a long route that repeats 'Savings, grid & solar, Grid tariffs & fuse protection' twice. Open the Advisor tab.
- README says of the plan score that it grades 'envelope, machine and operation'; the overall number averages only machine and operation. Compare the README with the score's calculation.
- Hot water is on by default in Quick setup and off by default in the full wizard, so the two routes give different houses to someone who changes nothing. Compare docs/setup.md with README step 6.

## Sources outside the repository

- Home Assistant, Nord Pool action: https://www.home-assistant.io/actions/nordpool.get_prices_for_date/ and https://www.home-assistant.io/integrations/nordpool (read through search results only)
- Predbat documentation: https://springfall2008.github.io/batpred/what-does-predbat-do and https://springfall2008.github.io/batpred/customisation (read through search results only)
