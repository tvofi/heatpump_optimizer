"""once.py CARD [CARD2]: where each rule of part C is still written by hand, per card. Run it on the merged card before the change and after it.
A line is a hit whether or not it may stay; stays.md names the ones that do. It finds spellings, so it does not replace reading."""
import re, sys
RULES = {
 "statesOf": r"(?<![\w.])[\w.]*hass\.states\b|hass && [\w.]*hass\.states",
 "storedPositions": r"typeof topo\.positions",
 "callOwn": r'callService(\.bind)?\(\s*"heatpump_optimizer"|callService\.bind',
 "say (What-if line)": r'out\.className = "wi-result',
 "applyTopology": r'"apply_topology"',
 "showNote": r'\.textContent = this\.(host\.setup\.)?note\b',
 "advisor send": r'"advisor\.apply_failed"',
 "CONFIRM_LAPSE_MS": r"\b8000\b",
 "storedText, storeText": r"localStorage\.(get|set)Item",
 "goTo": r"(dialog|this)\.scroll = 0;",
 "attrsOf": r"\.attributes\b",
 "statAttrs": r'attrsOf\((?:this|host\.plan|plan)\.statEntity\(|\.statEntity\([^()]*\)( \|\| \{\})?\)?\.attributes',
 "optimizerMode": r'"_optimizer_active"',
 "unread": r"restored === true",
 "away entities": r'"switch\.heat_pump_optimizer_away"|"datetime\.heat_pump_optimizer_away_return"|"binary_sensor\.heat_pump_optimizer_away_mode"',
 "derivedStatId": r"planId\.slice\(0, -planSuffix\.length\)",
 "parseStamp": r"Date\.parse\(p\.t\);\s*return Number\.isNaN",
 "laneStripTop": r"plotB - laneInset - ",
 "processPart": r"plant\.parts\.(find|some)\(\((\w)\) => \2\.kind === [\w\"]+\)",
 "processMoves": r"PROCESS_GRID\.minFlowVis",
 "pumpInlet": r"PLUMBING_CHOICES\.pump_inlet\[0\]",
 "metered": r"PROCESS_FLOW_UNITS\[",
 "topoSlot": r"\.find\(\(s\) => s\.key === key",
 "clampNum": r"Math\.min\([^;\n]*Math\.max\(|Math\.max\([^;\n]*Math\.min\(",
 "whyClock": r'hour: "2-digit"',
 "isDrawn": r"s\.visible && s\.hasData",
 "RUNNING_KW": r"[<>=,(]\s*0\.05\b",  # compared, given as a default, or passed on
 "PLAN_STEP_MS": r"\b15 \* 60(000| \* 1000)\b|\b900000\b",
 "processDegrees": r"fmtTemp\(Math\.round\(",
 "touches": r"end <= \w[\w.]* \|\| \w+(\.\w+)*\.start >=|end > \w+ && \w+(\.\w+)*\.start < ",
 "pressedData": r"\(ev\.target \|\| \{\}\)\.dataset",
 "timeUnder": r"timeAtClientX\([^;]*geomOfChart\(",
 "hitSize": r"_targetMinPx\(\) \* unitsPerPx",
 "_shareLeft": r"\(win\.end - now\) / \(win\.end - win\.start\)",
 "gradeText": r"\)\}/100`",
 "dayList": r"\^\[a-z\]\{2\}\(\?:\[-,\]",
 "windowFieldsHtml": r'"whatif\.window_start_aria"',
 "removeWindowHtml": r'"whatif\.remove_window_aria"',
 "windowIn": r'\|\| "00:00"',
 "isEntityId": r'\.includes\("\."\)',
}
cards = [open(p).read() for p in sys.argv[1:]]
for name, rx in RULES.items():
    hits = []
    for s in cards:
        lines = s.split("\n")
        at = sorted({s.count("\n", 0, m.start()) + 1 for m in re.finditer(rx, s)})
        hits.append([n for n in at if not re.match(r"\s*(//|\*|/\*)", lines[n - 1])])
    print(f"{name:24} " + "   ".join(f"{len(h):3} {h if len(h) < 13 else str(h[:12])[:-1] + ', ..]'}" for h in hits))
