"""fewer.py CARD OUT: part C on the study base: five owners for the repetitions that are real. Every edit must match once."""
import re, sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def sub(old, new, n=1):
    global s
    if s.count(old) != n: sys.exit(f"{s.count(old)} matches, wanted {n}: {old[:90]!r}")
    s = s.replace(old, new)
# 1. the entity states Home Assistant has sent
sub('/** Whether an entity id is a sensor\'s and ends in `suffix`. */', '/** The entity states Home Assistant has sent; none before it has sent any. */\nconst statesOf = (hass) => (hass && hass.states) || {};\n\n/** Whether an entity id is a sensor\'s and ends in `suffix`. */')
sub("const states = (this.hass && this.hass.states) || {};", "const states = statesOf(this.hass);")
sub("const states = (this.host.hass && this.host.hass.states) || {};", "const states = statesOf(this.host.hass);", 2)
sub("const states = (this._hass && this._hass.states) || {};", "const states = statesOf(this._hass);")
# 2. the box positions the integration stores
sub('/** The entity states Home', '/** Where the reader has put the boxes of the drawing, by place; empty when none was moved. */\nconst storedPositions = (topo) =>\n  topo.positions && typeof topo.positions === "object" ? topo.positions : {};\n\n/** The entity states Home')
sub('''  const stored =
    topo.positions && typeof topo.positions === "object" ? topo.positions : {};
''', "  const stored = storedPositions(topo);\n")
sub('''      const positions =
        topo.positions && typeof topo.positions === "object"
          ? topo.positions
          : {};
''', "      const positions = storedPositions(topo);\n")
# 3. a hand-made plan's service call and its refusal
sub('''    Promise.resolve(
      this.host.hass.callService(
        "heatpump_optimizer",
        "apply_manual_plan",
        payload,
        undefined,
        false,
        true
      )
    )
      .then((response) => {
        this.dirty = false;
''', '''    // The three last arguments ask for the service's answer.
    this.send("apply_manual_plan", [payload, undefined, false, true], "errors.could_not_apply",
      (response) => {
        this.dirty = false;
''')
sub('''        this.slotResult(L("slots.pinned_result", { until: when }), "cheaper");
      })
      .catch((err) => {
        this.slotResult(
          failedCall(this.host.hass, "errors.could_not_apply", err),
          "dearer"
        );
      });
  }
''', '''        this.slotResult(L("slots.pinned_result", { until: when }), "cheaper");
      });
  }

  /** Call one of the integration's services for the hand-made plan. A refusal is said on the slot line. */
  send(service, args, failKey, done) {
    Promise.resolve(this.host.hass.callService("heatpump_optimizer", service, ...args))
      .then(done)
      .catch((err) => this.slotResult(failedCall(this.host.hass, failKey, err), "dearer"));
  }
''')
sub('''    Promise.resolve(
      this.host.hass.callService("heatpump_optimizer", "clear_manual_plan", {})
    )
      .then(() => {
        this.reset();
        this.slotResult(L("slots.back_to_auto_result"));
        this.host.render();
      })
      .catch((err) => {
        this.slotResult(
          failedCall(this.host.hass, "errors.could_not_clear", err),
          "dearer"
        );
      });
''', '''    this.send("clear_manual_plan", [{}], "errors.could_not_clear", () => {
      this.reset();
      this.slotResult(L("slots.back_to_auto_result"));
      this.host.render();
    });
''')
# 4. which lane a pointer or key landed on, and at what time
m = re.search(r"const onDown = \(svg, ev\) => \{\n", s); a = s.rfind("\n", 0, m.start()) + 1
sub('''      const target = ev.target || {};
      const data = target.dataset || {};
      if (!data.channel) return;
      const at = timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg));
      if (at === null) return;
''', '''      const { data, at } = laneHit(svg, ev);
      if (at === null) return;
''')
sub('''      const data = (ev.target || {}).dataset || {};
      if (!data.channel) return;
      const at = timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg));
      if (at === null) return;
''', '''      const { data, at } = laneHit(svg, ev);
      if (at === null) return;
''')
s = s[:a] + '''    // The lane or slot under the pointer and the time there; `at` is null off the lanes.
    const laneHit = (svg, ev) => {
      const data = (ev.target || {}).dataset || {};
      return { data, at: data.channel ? timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg)) : null };
    };
''' + s[a:]
# 5. a What-if button reads the open fields before it uses the draft
sub("  onAddWindow(ev) {\n    stop(ev);\n    this.onSlotEdit(ev);\n    this.draft().dhwWindows", '''  /** A press on one of the panel's buttons: the draft, with what the open fields say read first. */
  pressedDraft(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    return this.draft();
  }

  onAddWindow(ev) {
    this.pressedDraft(ev).dhwWindows''')
sub("  onAddQuietWindow(ev) {\n    stop(ev);\n    this.onSlotEdit(ev);\n    const d = this.draft();\n", "  onAddQuietWindow(ev) {\n    const d = this.pressedDraft(ev);\n")
sub("  onApplySlots(ev) {\n    stop(ev);\n    this.onSlotEdit(ev);\n", "  onApplySlots(ev) {\n    this.pressedDraft(ev);\n")
sub("  async onSaveSchedule(ev) {\n    stop(ev);\n    this.onSlotEdit(ev);\n\n", "  async onSaveSchedule(ev) {\n    const draft = this.pressedDraft(ev);\n")
i = s.index("  async onSaveSchedule(ev) {"); old = "    const draft = this.draft();\n    const problem = windowProblemText(draft);\n"
assert old in s[i:i + 900]; s = s[:i] + s[i:].replace(old, "    const problem = windowProblemText(draft);\n", 1)
Path(sys.argv[2]).write_text(s)
