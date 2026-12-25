"""meaning.py IN OUT [--calls]: the repetitions the counter does not see, on the output of fewer.py. --calls: part 1 alone. Every edit must match the stated number of times."""
import re, sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
CALLS = {"service", "advisor", "topology", "say", "lapse", "store", "page"}  # part 1; the rest is part 2
class Skip:
    def __contains__(self, name): return "--calls" in sys.argv and name not in CALLS
skip = Skip()
step = ""
misses = []
bad = misses.append
def sub(old, new, n=1):
    global s
    if step in skip: return
    if s.count(old) != n: return bad(f"[{step}] {s.count(old)} matches, wanted {n}: {old[:110]!r}")
    s = s.replace(old, new)
def rx(old, new, n=1):
    global s
    if step in skip: return
    s, k = re.subn(old, new, s, flags=re.S)
    if k != n: return bad(f"[{step}] {k} matches, wanted {n}: {old[:110]!r}")
def before(anchor, text): sub(anchor, text + anchor)

# --- calls, outcomes ---
step = "service"   # the integration's own services: 15 calls; "answer" is the three last arguments
before("/** The line `key` with a failed service call's reason in it;", '''/** Call one of the integration's own services; with `answer`, the promise holds what the service says back. */
const callOwn = (hass, service, data, answer = false) =>
  hass.callService("heatpump_optimizer", service, data, ...(answer ? [undefined, false, true] : []));

''')
sub('return Promise.resolve(hass.callService("heatpump_optimizer", "set_boost", data))', 'return Promise.resolve(callOwn(hass, "set_boost", data))')
sub('''host.hass.callService("heatpump_optimizer", "debug_collect",
      { action, entry_id: entryId }, undefined, false, true);''', '''callOwn(host.hass, "debug_collect", { action, entry_id: entryId }, true);''')
sub('host.hass.callService("heatpump_optimizer", svc, args, undefined, false, true)', 'callOwn(host.hass, svc, args, true)')
sub('await this.host.hass.callService("heatpump_optimizer", "apply_schedule", {', 'await callOwn(this.host.hass, "apply_schedule", {')
sub('''await this.host.hass.callService(
        "heatpump_optimizer",
        "simulate_plan",
        this.overrides(),
        undefined,
        false,
        true
      );''', 'await callOwn(this.host.hass, "simulate_plan", this.overrides(), true);')
sub('await hass.callService("heatpump_optimizer", "apply_topology", data);', 'await callOwn(hass, "apply_topology", data);')
sub('''await this.host.hass.callService(
            "heatpump_optimizer",
            "assign_entity",
            payload
          );''', 'await callOwn(this.host.hass, "assign_entity", payload);')
sub('''    // The three last arguments ask for the service's answer.
    this.send("apply_manual_plan", [payload, undefined, false, true], "errors.could_not_apply",
''', '''    this.send("apply_manual_plan", [payload, true], "errors.could_not_apply",
''')
sub('Promise.resolve(this.host.hass.callService("heatpump_optimizer", service, ...args))', 'Promise.resolve(callOwn(this.host.hass, service, ...args))')
sub('const call = canCall(hass) ? hass.callService.bind(hass) : null;', 'const setAway = (data) => { if (canCall(hass)) callOwn(hass, "set_away", data); };')
sub('''        if (call) {
          call("heatpump_optimizer", "set_away", {
            active: !!toggle.checked,
          });
        }
''', '''        setAway({ active: !!toggle.checked });
''')
rx(r'''        if \(call\) \{
          call\("heatpump_optimizer", "set_away", \{
            return_time: ret\.value \|\| "",?
          \}\);
        \}
''', '''        setAway({ return_time: ret.value || "" });
''')

step = "advisor"   # R1b
rx(r'''      try \{
        await host\.hass\.callService\("heatpump_optimizer", "apply_schedule", \{
          dhw_setpoint: to,
        \}\);
        note\(L\("advisor\.applied_setpoint", \{ to \}\)\);
      \} catch \(err\) \{
        note\(failedCall\(host\.hass, "advisor\.apply_failed", err\)\);
      \}
''', '''      await send("apply_schedule", { dhw_setpoint: to }, L("advisor.applied_setpoint", { to }));
''')
rx(r'''      try \{
        await host\.hass\.callService\("heatpump_optimizer", "assign_entity", \{
          key: "mixing_valve_target_entity", entity_id: "", manual_setpoint: to,
        \}\);
        note\(L\("advisor\.applied", \{ to \}\)\);
      \} catch \(err\) \{
        note\(failedCall\(host\.hass, "advisor\.apply_failed", err\)\);
      \}
''', '''      await send("assign_entity",
        { key: "mixing_valve_target_entity", entity_id: "", manual_setpoint: to }, L("advisor.applied", { to }));
''')
rx(r'''      try \{
        await host\.hass\.callService\("heatpump_optimizer", "restore_learned_snapshot",
          act === "adopt_refit" \? \{ source: "refit" \} : \{\}\);
        note\(L\("advisor\.restarted"\)\);
      \} catch \(err\) \{
        note\(failedCall\(host\.hass, "advisor\.apply_failed", err\)\);
      \}
''', '''      await send("restore_learned_snapshot", act === "adopt_refit" ? { source: "refit" } : {}, L("advisor.restarted"));
''')
before('  onButton(root, ".fact-act", async (btn, ev) => {\n', '''  /** Send a row's advice; the status line says `done`, or why it was refused. */
  const send = async (service, data, done) => {
    try {
      await callOwn(host.hass, service, data);
      note(done);
    } catch (err) {
      note(failedCall(host.hass, "advisor.apply_failed", err));
    }
  };
''')

step = "topology"  # R1a, with the status line of the Setup tab
rx(r'''    if \(!canCall\(this\.host\.hass\)\) return;
    const note = inCard\(this\.host, "\.setup-result"\);
    const label = ed\.match\.label;
    try \{
      await this\.host\.hass\.callService\("heatpump_optimizer", "apply_topology", \{
        layout: ed\.match\.key,
        positions: ed\.positions,
      \}\);
.*?    if \(note\) note\.textContent = this\.host\.setup\.note \|\| "";
''', '''    await this.host.setup.applyTopology(
      { layout: ed.match.key, positions: ed.positions }, ed.match.label, () => { this.edit = null; });
''')
sub('async applyTopology(data, labelKey, onSaved = () => {}) {', 'async applyTopology(data, label, onSaved = () => {}) {')
sub('this.note = L("setup.saved_reloading", { label: L(labelKey) });', '''// The write reloads the integration, so the topology the card draws from is replaced a
      // moment later; say so rather than leave a diagram that has not caught up looking wrong.
      this.note = L("setup.saved_reloading", { label });''')
sub('...this.plumbingDraft }, "setup.plumbing", () =>', '...this.plumbingDraft }, L("setup.plumbing"), () =>')
sub('this.applyTopology({ [tank]: on }, "setup.tanks")', 'this.applyTopology({ [tank]: on }, L("setup.tanks"))')
sub('''    const note = inCard(this.host, ".setup-result");
    if (note) note.textContent = this.note || "";
  }
''', '''    this.showNote();
  }

  /** Write the status line into the page as it stands. */
  showNote() {
    const line = inCard(this.host, ".setup-result");
    if (line) line.textContent = this.note || "";
  }
''')
sub('        const note = inCard(this.host, ".setup-result");\n        // Assigning nothing', '        // Assigning nothing')
sub('          if (note) note.textContent = this.note;\n', '          this.showNote();\n')
sub('        if (note) note.textContent = this.note || "";\n        // Success closed', '        this.showNote();\n        // Success closed')

step = "say"       # the What-if result line, 12 writes
rx(r'out\.className = "wi-result";\n(\s+)out\.textContent = ([^;]+);', r'this.say(out, \2);', 4)
rx(r'out\.className = "wi-result (dearer|cheaper)";\n(\s+)out\.textContent = ([^;]+);', r'this.say(out, \3, "\1");', 8)
before('  cancelPendingSave() {\n', '''  /** Write the result line; `tone` colours it ("cheaper", "dearer"). */
  say(out, text, tone = "") {
    out.className = `wi-result${tone && ` ${tone}`}`;
    out.textContent = text;
  }

''')

step = "lapse"     # an armed confirmation's life
sub("setTimeout(() => this.cancelPendingSave(), 8000)", "setTimeout(() => this.cancelPendingSave(), CONFIRM_LAPSE_MS)")
sub("setTimeout(() => this.disarmClear(picker), 8000)", "setTimeout(() => this.disarmClear(picker), CONFIRM_LAPSE_MS)")
before("/** True when Home Assistant can take a service call. */", "/** How long a button that asks to be pressed again stays armed. */\nconst CONFIRM_LAPSE_MS = 8000;\n\n")

step = "store"     # the browser's own storage: 6 guarded accesses
before("/** True when Home Assistant can take a service call. */", '''/** A value this browser keeps for the card; null when there is none or storage is off. */
function storedText(key) {
  try {
    return typeof localStorage !== "undefined" ? localStorage.getItem(key) : null;
  } catch (_err) { return null; }
}

/** Keep `text` in this browser; with storage off or full the choice lasts until the next load. */
function storeText(key, text) {
  try {
    if (typeof localStorage !== "undefined") localStorage.setItem(key, text);
  } catch (_err) { /* nothing to keep it in */ }
}

''')
rx(r'''    try \{
      if \(typeof localStorage !== "undefined"\) \{
        const raw =
          localStorage\.getItem\(this\.storageKey\(cfg\)\) \|\|
          localStorage\.getItem\(this\.storageKeyLegacy\(cfg\)\);
        if \(raw\) \{
          const saved = JSON\.parse\(raw\);
          if \(saved && typeof saved === "object"\) \{
            for \(const s of SERIES_DEFS\) \{
              if \(typeof saved\[s\.key\] === "boolean"\) \{
                hidden\[s\.key\] = saved\[s\.key\];
              \}
            \}
          \}
        \}
      \}
    \} catch \(e\) \{''', '''    const raw = storedText(this.storageKey(cfg)) || storedText(this.storageKeyLegacy(cfg));
    try {
      const saved = JSON.parse(raw);
      if (saved && typeof saved === "object") {
        for (const s of SERIES_DEFS) {
          if (typeof saved[s.key] === "boolean") hidden[s.key] = saved[s.key];
        }
      }
    } catch (e) {''')
rx(r'''    try \{
      if \(typeof localStorage !== "undefined" && this\.host\.config\) \{
        localStorage\.setItem\(
          this\.storageKey\(this\.host\.config\),
          JSON\.stringify\(this\.hidden\)
        \);
      \}
    \} catch \(e\) \{
      /\* ignore quota / disabled storage \*/
    \}
''', '''    if (this.host.config) storeText(this.storageKey(this.host.config), JSON.stringify(this.hidden));
''')
rx(r'''  try \{
    if \(typeof localStorage !== "undefined" && cfg && host\.legend\) \{
      const saved = localStorage\.getItem\((`[^`]+`)\);
      if \(saved === "true"\) shown = true;
      else if \(saved === "false"\) shown = false;
    \}
  \} catch \(e\) \{
    /\* ignore storage error \*/
  \}
''', r'''  if (cfg && host.legend) {
    const saved = storedText(\1);
    if (saved === "true") shown = true;
    else if (saved === "false") shown = false;
  }
''')
rx(r'''    try \{
      if \(typeof localStorage !== "undefined" && host\.config && host\.legend\) \{
        localStorage\.setItem\((`[^`]+`), next \? "true" : "false"\);
      \}
    \} catch \(e\) \{
      /\* ignore storage error \*/
    \}
''', r'''    if (host.config && host.legend) storeText(\1, next ? "true" : "false");
''')
rx(r'''  try \{
    return typeof localStorage !== "undefined"
      && localStorage\.getItem\(FEEDBACK_DISMISS_KEY\) === "1";
  \} catch \(_err\) \{ return false; \}
''', '''  return storedText(FEEDBACK_DISMISS_KEY) === "1";
''')
rx(r'''  try \{
    if \(typeof localStorage !== "undefined"\) localStorage\.setItem\(FEEDBACK_DISMISS_KEY, "1"\);
  \} catch \(_err\) \{[^\n]*
''', '''  storeText(FEEDBACK_DISMISS_KEY, "1");
''')

step = "page"      # open one of the dialog's pages from its top
sub('  host.dialog.page = "setup";\n  host.dialog.scroll = 0;\n', '  host.dialog.goTo("setup");\n')
sub('      host.dialog.page = "plan";\n      host.dialog.scroll = 0;\n', '      host.dialog.goTo("plan");\n')
sub('        this.page = page;\n        this.scroll = 0;\n', '        this.goTo(page);\n')
before('  /** The page to draw: "setup" when chosen, "plan" otherwise. */', '''  /** Turn to `page`, from its top. */
  goTo(page) {
    this.page = page;
    this.scroll = 0;
  }

''')

# --- Home Assistant's states ---
step = "states"    # R1c, and one entity's state
sub("    const states = this._hass.states || {};\n", "    const states = statesOf(this._hass);\n")
sub("  return Object.keys(hass.states || {})\n    .filter((id) => id.startsWith(\"ai_task.\") && (Number(hass.states[id]", "  const states = statesOf(hass);\n  return Object.keys(states)\n    .filter((id) => id.startsWith(\"ai_task.\") && (Number(states[id]")
sub("  const states = hass && hass.states;\n  if (!states) return false;\n  return Object.values(states)", "  return Object.values(statesOf(hass))")
sub("    if (!this.hass || !this.hass.states) return undefined;\n    return this.hass.states[entityId];\n", "    return statesOf(this.hass)[entityId];\n")
sub("        const st = id && this.hass && this.hass.states[id];\n", "        const st = this.stateOf(id);\n")
sub("  const states = host._hass && host._hass.states;\n  return (id && states && states[id]) || null;\n", "  return host.plan.stateOf(id) || null;\n")
sub('''    const st = this.host.hass && this.host.hass.states
      ? this.host.hass.states[slot.entity]
      : null;
''', "    const st = this.host.plan.stateOf(slot.entity);\n")

step = "attrs"     # a state object's attributes, none without one
before("/** The entity states Home Assistant has sent;", "/** A state object's attributes; none without one. */\nconst attrsOf = (st) => (st && st.attributes) || {};\n\n")
for old, new, n in (
  ("((states[id] && states[id].attributes) || {})", "attrsOf(states[id])", 1),
  ("(st && st.attributes && st.attributes.unique_id)", "attrsOf(st).unique_id", 1),
  ("((st && st.attributes) || {})", "attrsOf(st)", 3),
  ("(((states[id] || {}).attributes) || {})", "(attrsOf(states[id]))", 1),
  ("= (st && st.attributes) || {};", "= attrsOf(st);", 3),
  ("((plan.statEntity(HEALTH_STATUS_SUFFIX) || {}).attributes || {})", "attrsOf(plan.statEntity(HEALTH_STATUS_SUFFIX))", 1),
  ("(plan.statEntity(HEALTH_STATUS_SUFFIX) || {}).attributes || {}", "attrsOf(plan.statEntity(HEALTH_STATUS_SUFFIX))", 1),
  ('(((plan.statEntity("_plan_monthly_savings") || {}).attributes) || {})', 'attrsOf(plan.statEntity("_plan_monthly_savings"))', 1),
  ("(planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX) || { attributes: {} }).attributes.input_ages_minutes", "attrsOf(planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX)).input_ages_minutes", 1),
  ("((state(key) || {}).attributes || {})", "attrsOf(state(key))", 1),
  ("((states[id] || {}).attributes || {})", "attrsOf(states[id])", 1),
  ("(dhwSt && dhwSt.attributes) || {}", "attrsOf(dhwSt)", 1),
  ("plan.currency(st && st.attributes && st.attributes.unit_of_measurement)", "plan.currency(attrsOf(st).unit_of_measurement)", 1),
  ("st && st.attributes && st.attributes.fuse_advisor", "attrsOf(st).fuse_advisor", 1),
  ("!!(st && st.attributes && st.attributes.active_now)", "!!attrsOf(st).active_now", 1),
  ("last ? last.x.attributes || {} : {}", "attrsOf(last && last.x)", 1),
  ("(ext.attributes && ext.attributes.block_ignored === true)", "(attrsOf(ext).block_ignored === true)", 1),
): sub(old, new, n)
rx(r"\((\w+)\.attributes && \1\.attributes\.restored === true\)", r"(attrsOf(\1).restored === true)", 2)
rx(r"\b(st|narrative) && \1\.attributes && \1\.attributes\.(items|lines|price_tiles)\b", r"attrsOf(\1).\2", 3)
rx(r"(?<!\w)\((\w+)\.attributes \|\| \{\}\)", r"attrsOf(\1)", 5)
sub("JSON.stringify(sw.attributes || {})", "JSON.stringify(attrsOf(sw))")
rx(r"(const (?:a|attrs) = |hasNoState\(st\) \? null : )st\.attributes \|\| \{\};", r"\1attrsOf(st);", 6)
rx(r"\((\w+)\.attributes && \1\.attributes\.unit_of_measurement\)", r"attrsOf(\1).unit_of_measurement", 2)
for old, new in (
  ("readNumber(st.attributes && st.attributes[attr])", "readNumber(attrsOf(st)[attr])"),
  ("[x.state, x.attributes || {}]", "[x.state, attrsOf(x)]"),
  ("on(x) && x.attributes && x.attributes.block_release) lines.push(L(\"boost.held\", { reason: x.attributes.block_release", "on(x) && attrsOf(x).block_release) lines.push(L(\"boost.held\", { reason: attrsOf(x).block_release"),
  ("on(r.space) && r.space.attributes && r.space.attributes.cooling_not_blocked", "on(r.space) && attrsOf(r.space).cooling_not_blocked"),
  ("plan.statEntity(ADVISOR_SUFFIXES.restart).attributes || {}", "attrsOf(plan.statEntity(ADVISOR_SUFFIXES.restart))"),
  ('st.state !== "unavailable" && st.attributes && st.attributes.feedback_gaps', 'st.state !== "unavailable" && attrsOf(st).feedback_gaps'),
  ("states[id].attributes?.supported_features", "attrsOf(states[id]).supported_features"),
  ("    const a = st && st.attributes;\n    if (!a) return false;\n", "    const a = attrsOf(st);\n"),
  ("st && st.attributes && Array.isArray(st.attributes.savings_months)\n      ? st.attributes.savings_months", "Array.isArray(attrsOf(st).savings_months)\n      ? attrsOf(st).savings_months"),
  ('st && st.attributes && st.attributes.scenario_savings && typeof st.attributes.scenario_savings === "object"\n      ? st.attributes.scenario_savings', 'attrsOf(st).scenario_savings && typeof attrsOf(st).scenario_savings === "object"\n      ? attrsOf(st).scenario_savings'),
): sub(old, new)

step = "restored"  # a sensor nobody has written since Home Assistant started
rx(r"\(!(\w+)(\s*)\|\| \(attrsOf\(\1\)\.restored === true\)\)", r"unread(\1)", 2)
before("/** The entity states Home Assistant has sent;", "/** Whether a sensor has said nothing since Home Assistant started: not there, or brought back from before. */\nconst unread = (st) => !st || attrsOf(st).restored === true;\n\n")
step = "statattrs" # a statistic's attributes
rx(r'attrsOf\((plan)\.statEntity\((HEALTH_STATUS_SUFFIX|"_plan_monthly_savings"|ADVISOR_SUFFIXES\.restart)\)\)', r"statAttrs(\1, \2)", 4)
rx(r'  const st = plan\.statEntity\("_plan_optimization_score"\);\n  const attrs = attrsOf\(st\);\n', '  const attrs = statAttrs(plan, "_plan_optimization_score");\n')
rx(r'  const st = plan\.statEntity\("_plan_optimization_score"\);\n  const tiles = attrsOf\(st\)\.price_tiles;', '  const tiles = statAttrs(plan, "_plan_optimization_score").price_tiles;')
before("/** A binary sensor on the plan sensors' device (`planTwin`). */", "/** What the statistic `suffix` publishes beside its state; nothing without it. */\nconst statAttrs = (plan, suffix) => attrsOf(plan.statEntity(suffix));\n\n")

step = "mode"      # the optimizer's mode, 3 readers
sub('''    const mode = planTwin(this.plan, "switch", "_optimizer_active");
    parts.push(mode && mode.attributes ? String(mode.attributes.mode) : "-");
''', '''    parts.push(String(optimizerMode(this.plan)));
''')
sub('''    const mode = planTwin(this.plan, "switch", "_optimizer_active");
    const modeBoost = !!(mode && mode.attributes && mode.attributes.mode === "boost");
''', '''    const modeBoost = optimizerMode(this.plan) === "boost";
''')
sub('''    const sw = planTwin(plan, "switch", "_optimizer_active");
    const mode = sw && sw.attributes ? sw.attributes.mode : null;
''', '''    const mode = optimizerMode(plan);
''')
before("/** A binary sensor on the plan sensors' device (`planTwin`). */", '''/** The mode the optimizer's own switch names, or undefined. */
function optimizerMode(plan) {
  return attrsOf(planTwin(plan, "switch", "_optimizer_active")).mode;
}

''')

step = "away"      # the three away entities, each named twice
rx(r'''    return \[
      \["switch\.heat_pump_optimizer_away".*?    \]
      \.map\(\(\[pinned, prefix, suffix\]\) => \{
        const id = this\._findPinnedEntity\(pinned, prefix, suffix\);
''', '''    return Object.keys(AWAY_ENTITIES)
      .map((name) => {
        const id = this._awayEntity(name);
''')
sub("  _findPinnedEntity(pinnedId, domainPrefix, uniqueSuffix) {\n", '''  /** The entity of `AWAY_ENTITIES` called `name`: under its own id, else by its unique id; null when there is none. */
  _awayEntity(name) {
    const [pinnedId, domainPrefix, uniqueSuffix] = AWAY_ENTITIES[name];
''')
rx(r'this\._findPinnedEntity\(\s*"switch\.heat_pump_optimizer_away", "switch\.", "_away"\s*\)', 'this._awayEntity("on")')
rx(r'this\._findPinnedEntity\(\s*"datetime\.heat_pump_optimizer_away_return", "datetime\.", "_away_return"\s*\)', 'this._awayEntity("back")')
rx(r'this\._findPinnedEntity\(\s*"binary_sensor\.heat_pump_optimizer_away_mode", "binary_sensor\.", "_away_mode"\s*\)', 'this._awayEntity("active")')
before("class PlanSource {\n", '''/** The away switch, its return time and the resolved mode: id, domain, end of the unique id. */
const AWAY_ENTITIES = {
  on: ["switch.heat_pump_optimizer_away", "switch.", "_away"],
  back: ["datetime.heat_pump_optimizer_away_return", "datetime.", "_away_return"],
  active: ["binary_sensor.heat_pump_optimizer_away_mode", "binary_sensor.", "_away_mode"],
};

''')

step = "derived"   # a statistic's id on the plan sensors' device
rx(r'''    const candidates = \[suffix\];
    if \(LEGACY_STAT_SUFFIXES\[suffix\]\) \{
      candidates\.push\(LEGACY_STAT_SUFFIXES\[suffix\]\);
    \}

    for \(const cand of candidates\) \{
      for \(const kind of \["space", "dhw"\]\) \{.*?return states\[candidate\];
          \}
        \}
      \}
    \}
''', '''    const own = derivedStatId(this, states, suffix, (planId) => planId && states[planId]);
    if (own) {
      this.statCache[suffix] = own;
      delete this.statMissAt[suffix];
      return states[own];
    }
''')
sub("    for (const cand of candidates) {\n", "    for (const cand of statSuffixes(suffix)) {\n")
rx(r'''      const forms = \[suffix\]\.concat\(LEGACY_STAT_SUFFIXES\[suffix\] \|\| \[\]\);
      for \(const form of forms\) \{
        for \(const kind of \["space", "dhw"\]\) \{.*?if \(states\[candidate\]\) return candidate;
          \}
        \}
      \}
''', '''      const own = derivedStatId(plan, states, suffix, Boolean);
      if (own) return own;
''')
sub("      for (const form of forms) {\n", "      for (const form of statSuffixes(suffix)) {\n")
before("/** The away switch, its return time", """/** A statistic's current id suffix, then its older one. */
const statSuffixes = (suffix) => [suffix].concat(LEGACY_STAT_SUFFIXES[suffix] || []);

/** The published id of the statistic `suffix` beside one of `plan`'s sensors that `usable` accepts, or null. */
function derivedStatId(plan, states, suffix, usable) {
  for (const form of statSuffixes(suffix)) {
    for (const kind of ["space", "dhw"]) {
      const planId = plan.resolveEntity(kind);
      if (!usable(planId)) continue;
      for (const planSuffix of PLAN_ID_DERIVE[kind]) {
        if (!planId.endsWith(planSuffix)) continue;
        const id = planId.slice(0, -planSuffix.length) + form;
        if (states[id]) return id;
      }
    }
  }
  return null;
}

""")

# --- owners that exist and were written out again ---
step = "stamp"
sub('''        const t = Date.parse(p.t);
        return Number.isNaN(t) ? null : t;
''', "        return parseStamp(p);\n")
step = "lanes"
sub('''      geom.laneTop === undefined
        ? plotB - laneInset - specs.length * (laneH + laneGap)
        : geom.laneTop;
''', "      laneStripTop(geom, specs.length);\n")
sub("    const laneTop =\n      laneStripTop", "    const laneTop = laneStripTop")
step = "process"
sub('!plant.parts.some((p) => p.kind === "diverter")', '!processPart(plant, "diverter")')
sub('charging && plant.parts.some((p) => p.kind === "diverter")', 'charging && !!processPart(plant, "diverter")')
sub('plant.parts.find((p) => p.kind === "mixing_valve")', 'processPart(plant, "mixing_valve")')
sub("const has = (kind) => plant.parts.some((p) => p.kind === kind);", "const has = (kind) => !!processPart(plant, kind);")
sub("if (Math.abs(m) < PROCESS_GRID.minFlowVis) return", "if (!processMoves(m)) return")
sub("coupling.inlet || PLUMBING_CHOICES.pump_inlet[0]", "pumpInlet(coupling)", 2)
before("/** The answers this plant offers, as the coordinator published them. */", "/** Where the heat pump's pipe enters the coupled tanks; the first choice when nobody has said. */\nconst pumpInlet = (coupling) => coupling.inlet || PLUMBING_CHOICES.pump_inlet[0];\n\n")
sub('''  const meter = read.num("flow_meter_entity");
  const meterM = meter === null ? null
    : Math.max(0, meter) * (PROCESS_FLOW_UNITS[read.unit("flow_meter_entity")] || 1 / 60) * est.water_kg_per_l;
''', '''  // A flow meter's reading as kg/s, or null; a unit nobody knows is read as litres a minute.
  const metered = (key) => {
    const v = read.num(key);
    return v === null ? null : Math.max(0, v) * (PROCESS_FLOW_UNITS[read.unit(key)] || 1 / 60) * est.water_kg_per_l;
  };
  const meterM = metered("flow_meter_entity");
''')
sub('  const house = read.num("house_flow_meter_entity");\n', '  const houseM = metered("house_flow_meter_entity");\n')
sub('''  if (house !== null) {
    known(feed, Math.max(0, house) * (PROCESS_FLOW_UNITS[read.unit("house_flow_meter_entity")] || 1 / 60) * est.water_kg_per_l, "measured");
''', '''  if (houseM !== null) {
    known(feed, houseM, "measured");
''')
sub("fmtTemp(Math.round(v * 10) / 10)", "processDegrees(v)", 2)
before('/** Formatted temperature text, or `"—"`. */', "/** A temperature as the process view writes it, to one decimal and without its unit. */\nconst processDegrees = (v) => fmtTemp(Math.round(v * 10) / 10);\n\n")
step = "slot"
sub("    const slot = (topo.slots || []).find((s) => s.key === key);\n", "    const slot = topoSlot(topo, key);\n")
sub("((topo && topo.slots) || []).find((s) => s.key === key && s.entity) || key in ages", "(topoSlot(topo, key) || {}).entity || key in ages")
step = "clamp"     # clampNum where the two ends cannot cross
for old, new, n in (
  ("Math.max(0, Math.min(23, Math.round(Number(hour) || 0)))", "clampNum(Math.round(Number(hour) || 0), 0, 23)", 1),
  ("Math.max(0, Math.min(W - colW, x))", "clampNum(x, 0, W - colW)", 1),
  ("Math.max(0, Math.min(SETUP_MAX_Y, y))", "clampNum(y, 0, SETUP_MAX_Y)", 1),
  ("Math.min(Math.max(c1x, xLo), xHi)", "clampNum(c1x, xLo, xHi)", 1),
  ("Math.min(Math.max(c2x, xLo), xHi)", "clampNum(c2x, xLo, xHi)", 1),
  ("Math.max(0, Math.min(100, barPct))", "clampNum(barPct, 0, 100)", 1),
  ("Math.min(30, Math.max(0, Math.round(to * 2) / 2))", "clampNum(Math.round(to * 2) / 2, 0, 30)", 1),
  ("Math.max(0, Math.min(1, Number(share) || 0))", "clampNum(Number(share) || 0, 0, 1)", 1),
  ("Math.min(24, Math.max(16, to))", "clampNum(to, 16, 24)", 1),
  ("Math.max(plotL, Math.min(plotR, scaleX(t)))", "clampNum(scaleX(t), plotL, plotR)", 1),
  ("Math.min(V.hi, Math.max(V.lo, Number.isFinite(litres) ? litres : V.litres))", "clampNum(Number.isFinite(litres) ? litres : V.litres, V.lo, V.hi)", 1),
  ("Math.min(1, Math.max(0, (val - lo) / Math.max(1, hi - lo)))", "clampNum((val - lo) / Math.max(1, hi - lo), 0, 1)", 1),
  ("Math.min(1.5, Math.max(0.03, m))", "clampNum(m, 0.03, 1.5)", 1),
  ("Math.min(1, Math.max(0, (tv - tr) / (tsrc - tr)))", "clampNum((tv - tr) / (tsrc - tr), 0, 1)", 1),
  ("Math.min(1, Math.max(0, (wood - tv) / 3))", "clampNum((wood - tv) / 3, 0, 1)", 1),
  ("Math.min(1, Math.max(0, x * l + y * m + z * s))", "clampNum(x * l + y * m + z * s, 0, 1)", 1),
  ("Math.min(1, Math.max(0, (t - 10) / Math.max(1, tMax - 10)))", "clampNum((t - 10) / Math.max(1, tMax - 10), 0, 1)", 1),
  ("Math.min(G.flowSpeedMax, Math.max(G.flowSpeedMin, G.flowSpeedScale * Math.abs(m)))", "clampNum(G.flowSpeedScale * Math.abs(m), G.flowSpeedMin, G.flowSpeedMax)", 1),
  ("""Math.min(
      DIALOG_FONT_PX_MAX,
      Math.max(DIALOG_FONT_PX_MIN, width * DIALOG_FONT_RATIO)
    )""", "clampNum(width * DIALOG_FONT_RATIO, DIALOG_FONT_PX_MIN, DIALOG_FONT_PX_MAX)", 1),
): sub(old, new, n)
step = "clock"     # the clock time in the card's language: whyClock is the owner
rx(r'  const time = when\.toLocaleTimeString\(ACTIVE_LANG, \{\s*hour: "2-digit",\s*minute: "2-digit",\s*\}\);', '  const time = whyClock(when);')
rx(r'  const time = new Date\(rows\[0\]\.t\)\.toLocaleString\(ACTIVE_LANG, \{\s*hour: "2-digit",\s*minute: "2-digit",\s*\}\);', '  const time = whyClock(rows[0].t);')
rx(r'label: d\.toLocaleTimeString\(ACTIVE_LANG, \{\s*hour: "2-digit",\s*minute: "2-digit",\s*\}\),', 'label: whyClock(t),')

# --- drawing ---
step = "drawn"
sub("series.filter((s) => s.visible && s.hasData)", "series.filter(isDrawn)", 2)
sub("(frame.scaleWith || []).filter((s) => s.visible && s.hasData)", "(frame.scaleWith || []).filter(isDrawn)")
rx(r"\(s\) => s\.field === field && s\.visible && s\.hasData", "(s) => s.field === field && isDrawn(s)")
rx(r"(\n(?:/\*\*(?:(?!\*/).)*\*/\n)?(?:function|const) parseStamp\b)", r"\n/** Whether a series is on the chart: switched on, with something to draw. */\nconst isDrawn = (s) => s.visible && s.hasData;\n\1")
step = "running"   # the power above which a step counts as running
sub("WHY_RUNNING_KW", "RUNNING_KW", s.count("WHY_RUNNING_KW"))
rx(r"\nconst RUNNING_KW = 0\.05;\n", "\n")
sub("threshold = 0.05", "threshold = RUNNING_KW", 2)
sub("if (p.v > 0.05 && sv !== undefined && sv > 0.05) {", "if (p.v > RUNNING_KW && sv !== undefined && sv > RUNNING_KW) {")
sub("Row.value > 0.05)", "Row.value > RUNNING_KW)", 2)
sub("spec.field, 0.05, PLAN_STEP_MS", "spec.field, RUNNING_KW, PLAN_STEP_MS", 2)
before("const SlotModel = {\n", "@@SM@@")
if step not in skip:
    i = max(s.rindex(x, 0, s.index("@@SM@@")) for x in ("\n/**", "\n// ----")); s = s.replace("@@SM@@", "")
    s = s[:i] + "\n/** Above this power, kW, a step counts as running. */\nconst RUNNING_KW = 0.05;\n" + s[i:]
step = "planstep"  # the planning step; PLAN_STEP_MS is the owner
sub("  return 15 * 60 * 1000;\n", "  return PLAN_STEP_MS;\n")
sub("stepMs = 15 * 60000)", "stepMs = PLAN_STEP_MS)")
sub("headTs[headI] - headTs[headI - 1] : 900000;", "headTs[headI] - headTs[headI - 1] : PLAN_STEP_MS;")
step = "touches"   # a run and a stretch of time that share any moment
sub("  /** Collapse per-step power into contiguous runs of \"on\". */", '''  /** Whether `run` and the time from `lo` to `hi` share a moment; ends that only meet share none. */
  touches: (run, lo, hi) => run.end > lo && run.start < hi,

  /** Collapse per-step power into contiguous runs of "on". */''')
sub(".filter((r) => r.end > lo && r.start < hi)", ".filter((r) => SlotModel.touches(r, lo, hi))")
sub("shown: !(run.end <= windowStart || run.start >= windowEnd)", "shown: SlotModel.touches(run, windowStart, windowEnd)")
sub("!(d.run.end <= lo || d.run.start >= hi)", "SlotModel.touches(d.run, lo, hi)")
sub("const locked = run.end <= lo || run.start >= hi;", "const locked = !SlotModel.touches(run, lo, hi);")
sub("if (run.end <= windowStart || run.start >= windowEnd) continue;", "if (!SlotModel.touches(run, windowStart, windowEnd)) continue;")
sub("if (run && (run.end <= lo || run.start >= hi)) menuOnly = true;", "if (run && !SlotModel.touches(run, lo, hi)) menuOnly = true;")
sub("if (run && run.end > lo && run.start < hi) {", "if (run && SlotModel.touches(run, lo, hi)) {")
sub("if (run.end <= view.start || run.start >= view.end) continue;", "if (!SlotModel.touches(run, view.start, view.end)) continue;")
step = "pressed"   # the data attributes of what was pressed, and the time under the pointer
sub("((ev.target || {}).dataset || {}).channel", "pressedData(ev).channel")
sub("(ev.target || {}).dataset || {}", "pressedData(ev)", 3)
sub("timeAtClientX(ev.currentTarget, ev.clientX, geomOfChart(this.host, ev.currentTarget))", "timeUnder(this.host, ev.currentTarget, ev.clientX)")
sub("timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg))", "timeUnder(this.host, svg, ev.clientX)")
sub("timeAtClientX(svg, clientX, geomOfChart(this.host, svg))", "timeUnder(this.host, svg, clientX)")
sub("timeAtClientX(fresh, drag.lastClientX, geomOfChart(this.host, fresh))", "timeUnder(this.host, fresh, drag.lastClientX)")
before("function chartSvgs(scope) {\n", '''/** The time at screen `clientX` on the chart `svg` of `host`, or null while it is not laid out. */
const timeUnder = (host, svg, clientX) => timeAtClientX(svg, clientX, geomOfChart(host, svg));

''')
before("/** Whether an entity id is a sensor's", "/** The data attributes of what an event landed on; none when it carries none. */\nconst pressedData = (ev) => (ev.target || {}).dataset || {};\n\n")
step = "hit"       # a target grown to the floor, 4 in the setup drawing
sub("const hitW = unitsPerPx > 0 ? Math.max(3.5, _targetMinPx() * unitsPerPx) : 3.5;", "const hitW = hitSize(3.5);")
rx(r"const hitH = unitsPerPx > 0\s*\? Math\.max\(h, _targetMinPx\(\) \* unitsPerPx\)\s*: h;", "const hitH = hitSize(h);")
rx(r"const hitH = unitsPerPx > 0\s*\? Math\.max\(hitBase, _targetMinPx\(\) \* unitsPerPx\)\s*: hitBase;", "const hitH = hitSize(hitBase);")
rx(r"const foldH = unitsPerPx > 0\s*\? Math\.max\(foldBase, _targetMinPx\(\) \* unitsPerPx\)\s*: foldBase;", "const foldH = hitSize(foldBase);")
rx(r"(\n  const unitsPerPx = drawnWidth > 0 \? W / drawnWidth : 0;\n)", r"\1  // A target no smaller than a finger or a pointer needs; as drawn until the width is known.\n  const hitSize = (size) => (unitsPerPx > 0 ? Math.max(size, _targetMinPx() * unitsPerPx) : size);\n")
step = "share"     # what is left of a boost
sub("Math.max(0, Math.min(1, (win.end - now) / (win.end - win.start)))", "@@", 2)
sub("(@@ * 100).toFixed(1)", "(this._shareLeft(win, now) * 100).toFixed(1)")
sub("!win ? 0 : @@;", "!win ? 0 : this._shareLeft(win, now);")
sub("  _leftText(win, now) {\n", "@@L")
if step not in skip:
    i = s.rindex("  /**", 0, s.index("@@L")); s = s.replace("@@L", "  _leftText(win, now) {\n")
    s = s[:i] + "  /** The part of the boost `win` still ahead, 1 to 0. */\n  _shareLeft(win, now) {\n    return clampNum((win.end - now) / (win.end - win.start), 0, 1);\n  }\n\n" + s[i:]
step = "grade"     # a score out of 100, or why there is none
sub("p.value === null ? `— ${p.reason}` : `${Math.round(p.value)}/100`", "gradeText(p.value, p.reason)", 2)
sub("value: `${Math.round(score)}/100`,", "value: gradeText(score),")
before("/** A sub-score in one line: its name, grade or reason, and its drivers. */", "/** A score out of 100, or a dash and the reason there is none. */\nconst gradeText = (value, reason) => (value === null ? `— ${reason}` : `${Math.round(value)}/100`);\n\n")
step = "days"      # what a list of days looks like
sub('''  const compact = t.replace(/\\s+/g, "");
  if (!/^[a-z]{2}(?:[-,][a-z]{2})*$/.test(compact)) return null;
  if (!compact.split''', '''  const compact = dayList(t);
  if (!compact || !compact.split''')
sub('''  const compact = t.replace(/\\s+/g, "");
  const tokens = DAY_TOKENS;
  if (!/^[a-z]{2}(?:[-,][a-z]{2})*$/.test(compact)) return [];
''', '''  const compact = dayList(t);
  const tokens = DAY_TOKENS;
  if (!compact) return [];
''')
before('const DAY_TOKENS = ["mo"', "@@D")
if step not in skip:
    i = s.rindex("/**", 0, s.index("@@D")); s = s.replace("@@D", "")
    s = s[:i] + '''/** A list of two-letter days ("tu-fr", "sa,su") without its spaces, or null for anything else. */
function dayList(word) {
  const list = word.replace(/\\s+/g, "");
  return /^[a-z]{2}(?:[-,][a-z]{2})*$/.test(list) ? list : null;
}

''' + s[i:]
step = "rows"      # a window's row in the two editors: the day and the two times, and the button that drops it
times = lambda days, a, b: f'''                  <select class="{days}" aria-label="${{esc(
                    L("whatif.window_days_aria", {{ n: i + 1 }})
                  )}}">${{daysOptionsHtml(w.days)}}</select>
                  <input type="time" class="{a}" step="900"
                    value="${{esc(w.start)}}" aria-label="${{esc(
                      L("whatif.window_start_aria", {{ n: i + 1 }})
                    )}}">
                  <span>–</span>
                  <input type="time" class="{b}" step="900"
                    value="${{esc(w.end)}}" aria-label="${{esc(
                      L("whatif.window_end_aria", {{ n: i + 1 }})
                    )}}">
'''
drop = lambda c: f'''<button type="button" class="{c}" data-index="${{i}}"
                    title="${{esc(L("whatif.remove"))}}" aria-label="${{esc(
                      L("whatif.remove_window_aria", {{ n: i + 1 }})
                    )}}">×</button>'''
sub(times("wi-win-days", "wi-win-start", "wi-win-end"), '''                  ${windowFieldsHtml(w, i, "wi-win-days", "wi-win-start", "wi-win-end")}
''')
sub(times("wi-quiet-days wi-win-days", "wi-quiet-start", "wi-quiet-end"), '''                  ${windowFieldsHtml(w, i, "wi-quiet-days wi-win-days", "wi-quiet-start", "wi-quiet-end")}
''')
sub(drop("wi-remove"), '${removeWindowHtml(i, "wi-remove")}'); sub(drop("wi-quiet-remove"), '${removeWindowHtml(i, "wi-quiet-remove")}')
before("class WhatIfPanel {\n", '''/** Row `i` of a list of windows: its days, its start and its end, each field under its own class. */
function windowFieldsHtml(w, i, days, start, end) {
  return `''' + times("${days}", "${start}", "${end}").strip() + '''`;
}

/** The button that drops row `i` of a list of windows. */
function removeWindowHtml(i, cls) {
  return `''' + drop("${cls}") + '''`;
}

''')
sub('''      days: (row.querySelector(".wi-win-days") || {}).value || "daily",
      start: (row.querySelector(".wi-win-start") || {}).value || "00:00",
      end: (row.querySelector(".wi-win-end") || {}).value || "00:00",
''', '''      ...windowIn(row, "wi-win"),
''')
sub('''        days: (row.querySelector(".wi-quiet-days") || {}).value || "daily",
        start: (row.querySelector(".wi-quiet-start") || {}).value || "00:00",
        end: (row.querySelector(".wi-quiet-end") || {}).value || "00:00",
''', '''        ...windowIn(row, "wi-quiet"),
''')
sub('    draft.dhwWindows = [...root.querySelectorAll(".wi-window")]', '''    // A row's window as its fields say it, `name` the start of their classes.
    const windowIn = (row, name) => {
      const said = (field, none) => (row.querySelector(`.${name}-${field}`) || {}).value || none;
      return { days: said("days", "daily"), start: said("start", "00:00"), end: said("end", "00:00") };
    };
    draft.dhwWindows = [...root.querySelectorAll(".wi-window")]''')
step = "entity"
rx(r'typeof cfg\.(\w+_entity) !== "string" \|\| !cfg\.\1\.includes\("\."\)', r"!isEntityId(cfg.\1)", 3)
rx(r"(\n(?:/\*\*(?:(?!\*/).)*\*/\n)?function parseConfig\()", r'\n/** Whether a value has the shape of an entity id. */\nconst isEntityId = (v) => typeof v === "string" && v.includes(".");\n\1')
if misses: sys.exit("\n".join(misses))
Path(sys.argv[2]).write_text(s)
