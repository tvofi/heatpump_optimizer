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
- **What shows the need:** Screenshots shots/plan-tab-wide.png and shots/phone-card-and-tabs.png: in the demo plan the house cools through the whole day and the line looks level. No entity states the lowest expected temperature. In simulated cold weather with the shipped limits the daytime average was 20.0 with 21 asked for, and nothing on the card would say so.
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
