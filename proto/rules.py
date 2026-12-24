"""rules.py <card.js>: per owner, a search for its RULE as written by hand (not the clone counter), outside the owner itself.
Every function with a hit must be listed with its number of sites and the reason; an unlisted one or another number is an open copy, exit 1.
A listed function whose sites are gone also fails."""
import re, sys
src = open(sys.argv[1]).read()
code = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m[0]), src, flags=re.S)
code = re.sub(r"(?m)^(\s*)//.*$", r"\1", code)
starts = [(m.start(), m[1] or m[2] or m[3]) for m in re.finditer(r"(?m)^(?:async )?function (\w+)|^const (\w+) = (?:async )?(?:\(|\w+ =>)|^  (?:async |static |get )*(\w+)\([^\n]*\) \{$", code)]
starts = [x for x in starts if x[1] not in ("if", "for", "while", "switch", "catch")]
classes = [(m.start(), m[1], code.index("\n}\n", m.start())) for m in re.finditer(r"(?m)^class (\w+)", code)]
def where(i):
    n = "top"
    for p, name in starts:
        if p > i: break
        n = name
    return next((f"{c}.{n}" for a, c, b in classes if a < i < b), n)
UN = r"(?:null|undefined)"
RULES = {  # owner(s): (search, the owners' own functions, {function that stays: (its sites, reason)})
 'isUnset': ('([\\w.\\[\\]]+) (?:=== (?:null|undefined) \\|\\||!== (?:null|undefined) &&)\\s*\\1 [!=]== (?:null|undefined)', 'isUnset', { }),
 'readNumber': ('=== ""[^\\n]{0,20}(?:\\?|\\|\\|)[^\\n]*Number\\(|Number\\.isFinite\\(Number\\(|!Number\\.isNaN\\(Number\\(', 'readNumber', {
   'quietServiceFields': (1, 'null reads 0 there today; readNumber would change it'),
   'buildSeries': (1, 'its own test: an empty text and Infinity count as usable there'),
   'idleWhyHtml': (1, 'null reads 0 there today; readNumber would change it'),
   'narrativeParts': (1, 'null reads 0 there today; readNumber would change it'),
   'priceTiles': (1, 'null reads 0 there today; readNumber would change it'),
 }),
 'hasNoState, stateNumber': ('"unavailable"|"unknown"', 'hasNoState', {
   'top': (2, 'words of the page texts'),
   'PlanSource.awayStripHtml': (2, 'a bare text, not a state object, with more empty spellings'),
   'BoostStrip.resolve': (2, 'unavailable alone; unknown is a live answer there'),
   'advisorRow': (2, 'gives the two states different answers'),
   'feedbackGaps': (1, 'unavailable alone; unknown is a live answer there'),
   'healthWaiting': (2, 'unknown counts only with a waiting_for'),
   'processReader': (2, 'a bare text, not a state object, with more empty spellings'),
   'HeatpumpOptimizerCard._savingsPageHtml': (1, 'unavailable alone; unknown is a live answer there'),
   'HeatpumpOptimizerProcessCard._bodyHtml': (2, 'a bare text, not a state object, with more empty spellings'),
   'defineCard': (1, 'a version, not a state'),
 }),
 'planState': ('stateOf\\(\\s*[\\w.]*resolveEntity\\(|resolveEntity\\((?!\\w+\\) \\{)', 'planState', {
   'PlanSource.forecastOf': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'PlanSource.estimatedPricesFrom': (2, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'PlanSource.statEntity': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'HistorySource.entityIds': (2, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'priceNow': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'planTwin': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'deviceTwin': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'configEntryId': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'healthPlanHtml': (2, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'HeatpumpOptimizerCard._signature': (3, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'HeatpumpOptimizerCard._chartBlock': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'HeatpumpOptimizerCard._buildSeries': (3, "needs the entity id itself, for a forecast, a twin's name or a device"),
   'HeatpumpOptimizerProcessCard._signature': (1, "needs the entity id itself, for a forecast, a twin's name or a device"),
 }),
 'setupTopology': ('["\\\']setup_topology["\\\']|\\.setup_topology\\b', 'setupTopology', { }),
 'inputProblemAttrs': ('planBinaryTwin\\([^)]*INPUT_PROBLEM_SUFFIX', 'inputProblemAttrs', {
   'healthSignature': (1, 'signs the whole state'),
   'inputAssigned': (1, 'reads the ages of a sensor without a state too'),
 }),
 'stop, consume': ('\\.stopPropagation\\(\\)|\\.preventDefault\\(\\)', 'stop consume', {
   'ViewWindow.onPanDown': (1, 'a pan prevents the default and lets the press travel on'),
 }),
 'isPressKey': ('[!=]== "Enter"|[!=]== " "', 'isPressKey', {
   'SetupPage.attach': (1, 'Enter alone assigns; Space opens the native list'),
 }),
 'listen, onButton, onPress, onField': ('addEventListener\\(', 'listen onButton onPress', {
   'PlanSource.bindAwayStrip': (4, 'one element from one of two selectors, already in hand'),
   'ViewWindow.onPanDown': (3, 'the window, for the length of one drag'),
   'ViewWindow.attach': (2, 'the drawings: wheel and pointer, not a click'),
   'attachSetupAssistant': (1, "one element in hand, or another event than an owner's"),
   'ExpandedDialog.sync': (4, 'the dialog itself: its click must not be stopped'),
   'LaneEditor.openMenu': (3, "one element in hand, or another event than an owner's"),
   'LaneEditor.attach': (9, "the drawings' and the drag's pointer events"),
   'SetupPage.attach': (7, 'the page and the picker already in hand: Escape, a press beside a row, typing, a changed choice, Enter'),
   'LayoutEditor.attach': (6, 'the canvas in hand: pointer events, a click and keys'),
   'HeatpumpOptimizerCard._render': (3, "the card's own click, and folds that need their index"),
   'HeatpumpOptimizerCard._attachChartEvents': (4, 'drawings, passive touch'),
   'HeatpumpOptimizerCardEditor._upgrade': (1, "one element in hand, or another event than an owner's"),
 }),
 'canCall': ('typeof [\\w.]*callService|![\\w.]*callService\\b', 'canCall', { }),
 'failedCall': ('serviceFailureText\\(', 'serviceFailureText failedCall', {
   'BoostStrip.press': (1, 'shows the bare reason, no line around it'),
 }),
 'mediaMatches': ('matchMedia\\(', 'mediaMatches', { }),
 'sameDay': ('toDateString\\(|get(?:FullYear|Month|Date)\\(\\) ===', 'sameDay', { }),
 'expiryText, untilSuffix': ('until_suffix\\", \\{|new Date\\([\\w.]*(?:expires_at|_until)|fmtExpiry\\(', 'fmtExpiry expiryText untilSuffix', {
   'BoostStrip._leftText': (1, 'a number already checked'),
 }),
 'inCard': ('shadowRoot(?:\\s*&&\\s*[\\w.]*shadowRoot)?\\s*\\.querySelector\\(', 'inCard', {
   'HeatpumpOptimizerCard._render': (2, 'the card asks its own root, just written'),
 }),
 'openEdit': ('\\bedit\\.active|\\bed\\.active', 'openEdit', { }),
 'isSensorNamed': ('startsWith\\("sensor\\."\\)', 'isSensorNamed', {
   'planEntityIds': (1, 'the domain alone, no suffix'),
   'isPlanEntityForKind': (1, 'the domain alone, no suffix'),
   'PlanSource.sensorCount': (1, 'the domain alone, no suffix'),
 }),
 'dayWord': ('"everyday"|"weekends"|=== "all"', 'dayWord', { }),
 'quietSpecs': ('action [!=]== "off"', 'quietSpecs', {
   'renderChart': (1, "one row's action, not the split of a draft"),
   'WhatIfPanel.quietGroupHtml': (1, "one row's action, not the split of a draft"),
   'HeatpumpOptimizerCard._buildSeries': (1, "one row's action, not the split of a draft"),
 }),
 'windowRows, windowProblemText': ('endOfDayAsMidnight\\(|quietOverlapProblem\\(|invalid_window_time\\"', 'endOfDayAsMidnight quietOverlapProblem windowRows windowProblemText', {
   'top': (6, 'the texts themselves'),
 }),
 'removeRow': ('\\.splice\\(', 'removeRow', {
   'slotHitGroups': (1, 'merges two hits'),
   'buildSeries': (1, 'drops an empty line'),
 }),
 'straightLine': ('join\\("? L ?"\\)|pathPoint\\(', 'pathPoint straightLine', {
   'smoothLine': (2, 'curves'),
 }),
 'layoutSegments': ('slice\\(1\\)\\.map\\(\\(\\w+, i\\) =>|\\[i - 1\\]|\\[i \\+ 1\\]', 'layoutSegments', {
   'HistorySource.actionRuns': (1, "needs the neighbour's index or values, not a pair of points"),
   'steppedLine': (1, "needs the neighbour's index or values, not a pair of points"),
   'smoothLine': (2, "needs the neighbour's index or values, not a pair of points"),
   'sharedSpanBands': (1, "needs the neighbour's index or values, not a pair of points"),
   'dhwCostPerDay': (1, "needs the neighbour's index or values, not a pair of points"),
   'processRoundedPath': (2, "needs the neighbour's index or values, not a pair of points"),
 }),
 'tankCoupling': ('templates \\|\\| \\{\\}\\)\\.coupling|templates\\.coupling', 'tankCoupling', {
   'plumbingDrawn': (3, 'writes the copy it draws'),
 }),
}
if __name__ == "__main__":
    bad = n = 0
    for owner, (pat, own, stays) in RULES.items():
        hits = {}
        for m in re.finditer(pat, code):
            hits.setdefault(where(m.start()), []).append(code.count("\n", 0, m.start()) + 1)
        left = {k: v for k, v in hits.items() if k.split(".")[-1] not in own.split()}
        print(f"\n{owner}: {len(left)} functions beside the owner")
        for k, v in left.items():
            want, why = stays.get(k, (0, ""))
            n += len(v); ok = len(v) == want; bad += not ok
            print(f"  {k} {','.join(map(str, v))}: {why if ok else f'OPEN COPY, {len(v)} sites where {want} are explained'}")
        for k in stays.keys() - left.keys(): bad += 1; print(f"  {k}: LISTED BUT GONE")
    print(f"\nRESULT rules={len(RULES)} sites_left={n} unexplained={bad}"); sys.exit(1 if bad else 0)
