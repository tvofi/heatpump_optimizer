Fourteen faults in how optional sensors are read, and the rules that let them in.

**When a sensor matters.** A house without hot water was told its tank sensor was missing, and one on Tibber that its old price sensor had a strange unit. `slot_use.SLOT_IN_USE` now says, per slot, when anything stands on it; the problem record, the price-unit notices and the export price ask it. A slot not in use still delivers its reading, so a wrong row can hide a notice and never a sensor (#5094, #5095). The two compressor frequency slots answer each for its own entity (#5096).

**How old a reading may be.** A house meter whose every report differs could not be told from one that reports only on change, and had no age limit: one dead at 6.4 kW was planned as 6.4 kW for ever. It is now refused after a day at one figure, or twice the longest stand it has shown, once it has been heard for a day. Time at nothing or at a standby draw counts for neither. Only the house meter is judged so: what one machine shows it may hold for as long as it runs steadily, so a dead pump, flow, COP or frequency sensor still has no limit, as on main. A lost valve target hands the plan back the configured one (#5140). Every entity is read by one reader that takes the caller's clock and has none of its own (#5469).

**What a reading may be.** A solar forecast or meter over 1000 kW and a flow temperature under 0 °C are no readings (#5267, #5275). A heat meter that does not see hot water gives no heat in a hot-water run, and such a run still counts as nothing put into the store (#5106). The rating given for a stove bounds the heat planned from it (#5165).

**What the plan makes of it.** A zone without a thermometer of its own is read by its rooms while all of them read, so a room at its target asks for no lift (#5279). The slab gets one verdict per cycle, on that cycle's mode (#5315). A cycle whose closing read fails keeps the mean of what was metered, if that is half of it or more (#5091). Both room sources go through one reader and are tested alike (#5364). One `clamp` in `const.py` gives the low end for a number that is none (#5404); it replaces the hand-written ones in the files this change touches, the others stay.

Beyond the findings: a lost hot water sensor leaves no reading behind, and the humidity past the forecast's end is none.

Not chosen: answering "not configured" for a slot not in use, because five of them still feed a value that is shown; an age limit for every meter, tried first and refused in review: a frequency sensor and a pump meter that lived were called dead after three hours of a steady run; and two verdicts on the slab kept in step, because the second has no other job.

Closes #5091
Closes #5094
Closes #5095
Closes #5096
Closes #5106
Closes #5140
Closes #5165
Closes #5267
Closes #5275
Closes #5279
Closes #5315
Closes #5364
Closes #5404
Closes #5469
