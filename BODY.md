The dashboard card wrote numbers with a fixed point and clocks in the language's usual form, whatever the reader's Home Assistant profile says. Chart text took its colour from the theme while the ground under it followed the dark-mode switch. And several small rules were spelled out at each use, which the new house card would have copied again.

- **Numbers and clocks** follow the profile's number and time format. A percentage is written one way in each language, and the German receipt keeps its capitals. A price under 0.20 per kWh has three decimals, so prices in euro no longer merge in the tooltip or on the axis.
- **Text and its ground come from one switch**: the chart's marks and lane labels with the whole drawing's ground, and the what-if panel's status words with their own. Dashed lines are drawn at full strength. Receipt amounts stay on one line with their unit.
- **The chart's current temperature says its own unit**, and the recorded past of a household in °F is converted to the plan's °C.
- **A step runs from 0.1 kW**, the program's own limit, and a test compares the two.
- **Shared blocks**: one helper each for a button's name, the lane strip's position, the layout editor's open edit, the three remove buttons, and the number, span and object tests.

Visible to an English reader without a profile format: amounts from 1,000 up are grouped, and the replay chart and the learned-gains text give the hour as `06:00 AM`.

Closes #4753
Closes #5123
Closes #5281
Closes #5288
Closes #5291
Closes #5294
Closes #5295
Closes #5302
Closes #5305
Closes #5398
Closes #5409
