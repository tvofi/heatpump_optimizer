Design done: d8961387fe21eb771b3eef8d38a3e3a6d626c7f5

R13-ALL-WELL on `design/r13-all-well`: `dev/audit/rounds/round13/DESIGN/r13-all-well/design.md`.

What it says
- One sensor, "House Status". Its state is the first of twelve that holds; its sentence is that state's translation in six languages; the card prints it and makes none of its own. The score moves to the Health page.
- One new pure module picks the state; every fact is asked of the part that owns it. Nothing is stored, the plan and the service calls stay as they are, no budget is raised.
- Counted over 72 simulated houses: a healthy year has 0 wrong days of 26,280, also with sensors that drop out (the cold alarm is the only notice such a year can raise there). Faults the pump or a sensor reports: 0 wrong days. A silent sensor is told at its age limit.
- The live review's thirteen points are all taken.

Weakest point
- A pump that stops without a signal reads fine on 1,018 of 1,693 faulty days, until the rooms are cold; hot water that is never heated on 1,682. Nobody measures either today.

Decided in the owner's place
- Ignoring a notice ends its line. Only "too cold" stays: that is measured now.
- A house the cold alarm can never judge never reads "All is well", but "No fault seen. A cold house would not be noticed."
- A missing reading shows at once: a wait would say "well" over it. A solar inverter asleep at night is no fault, nor is a notice that only asks about the settings.
- "Too cold" comes with the alarm, not sooner: every sooner rule called healthy days cold.
- Under the sentence, only from a plan in force: the rooms' low and high of the next day, when hot water is ready, when heating starts.
- "Still learning" carries no day number; without a meter the heat loss can never be confirmed, and the line does not wait for it.
- The pill loses "planning", "fallback" and "stale"; the saving takes two columns.

Question, with a recommendation
- The hot-water tank under the cold alarm (below 40 °C) as a group of its own? Recommended: 1,682 wrong days become 362, and 1,018 become 355.

Open: which of the 38 texts still at "needs a look" can stand for months in a healthy house; a COP sensor that is silent while the pump rests. Not measured: the sensor in a running Home Assistant; the cost of its 10 min tick; an inverter that wakes long after sunrise. The pictures were measured, not looked at.
