"""proto.py <card.js> <parts, e.g. 1234>: applies the prototype's parts in order; every replacement states its count"""
import sys,re
p=sys.argv[1]; parts=sys.argv[2]; s=open(p).read(); bad=[]
def sub(old,new,n=1):
    global s
    c=s.count(old)
    if c!=n: bad.append((c,n,old[:110]))
    s=s.replace(old,new)
def rx(pat,new,n=None):
    global s
    s,c=re.subn(pat,new,s)
    if n is not None and c!=n: bad.append((c,n,pat[:110]))
    return c
def before(anchor,text): sub(anchor,text+anchor)
H="    "
def block(head,foot,newhead,newfoot):  # a wiring loop: its body, one level out, between a new head and foot
    global s
    if s.count(head)!=1: bad.append((s.count(head),1,head[:110])); return
    i=s.index(head); j=s.index(foot,i); body=s[i+len(head):j]
    s=s[:i]+newhead+re.sub(r"(?m)^  ","",body)+newfoot+s[j+len(foot):]
if "1" in parts:  # a published value and a sensor's state
    before('/** The line a failed service call shows', '''/** A value nobody published: null or undefined. */
const isUnset = (v) => v === null || v === undefined;

/** A published value as a finite number, or null. `Number(null)` and
 * `Number("")` are 0, and 0 is finite -- without the first test a value the
 * backend published as None would read as a measured zero. */
function readNumber(raw) {
  if (isUnset(raw) || raw === "") return null;
  const n = Number(raw);
  return Number.isFinite(n) ? n : null;
}

/** True while an entity has no live state: missing, unavailable or unknown. */
const hasNoState = (st) =>
  !st || st.state === "unavailable" || st.state === "unknown";

/** An entity's live state as a finite number, or null. */
function stateNumber(st) {
  if (hasNoState(st)) return null;
  const n = Number(st.state);
  return Number.isFinite(n) ? n : null;
}

/** The state object of the plan sensor of one kind ("space", "dhw", "solar"). */
const planState = (plan, kind) => plan.stateOf(plan.resolveEntity(kind));

/** The system layout the integration publishes, or null before it does. */
const setupTopology = (plan) => plan.attrRaw("setup_topology", null);

''')
    sub('''function finiteProbe(probe) {
  if (probe === null || probe === undefined || probe === "") return null;
  const v = Number(probe);
  return Number.isFinite(v) ? v : null;
}

''','')
    rx(r'\bfiniteProbe\(','readNumber(')
    sub('''    const num = (v) => {
      if (v === null || v === undefined || v === "") return null;
      const n = Number(v);
      return Number.isFinite(n) ? n : null;
    };
    const missing = (row) =>
      row.state === "unavailable" || row.state === "unknown";
''','''    const num = readNumber;
    const missing = hasNoState;
''')
    sub('''/** A published value as a finite number, or null. `Number(null)` and
 * `Number("")` are 0, and 0 is finite -- without the first test a value the
 * backend published as None would read as a measured zero. */
function readNumber(raw) {
  if (raw === null || raw === undefined || raw === "") return null;
  const n = Number(raw);
  return Number.isFinite(n) ? n : null;
}

''','')
    sub('''    const raw = ((st && st.attributes) || {})[name];
    return raw === null || raw === undefined ? fallback : raw;''','''    const raw = ((st && st.attributes) || {})[name];
    return isUnset(raw) ? fallback : raw;''')
    sub('''    const st = this.stateOf(this.resolveEntity("space"));
    const raw = ((st && st.attributes) || {})[name];
    // `Number(null)` is 0''','''    // `Number(null)` is 0''')
    sub('''    if (raw === null || raw === undefined || raw === "") return fallback;
    const value = Number(raw);
    return Number.isFinite(value) ? value : fallback;''','''    const value = readNumber(this.attrRaw(name, null));
    return value === null ? fallback : value;''')
    sub('''    const st = this.statEntity(suffix);
    if (!st || st.state === "unavailable" || st.state === "unknown") {
      return null;
    }
    const v = Number(st.state);
    return Number.isFinite(v) ? v : null;''','''    return stateNumber(this.statEntity(suffix));''')
    sub('''/** An indoor state as a finite number, or null while it has no live value. */
function indoorValue(st) {
  if (!st || st.state === "unavailable" || st.state === "unknown") return null;
  const n = Number(st.state);
  return Number.isFinite(n) ? n : null;
}

''','')
    rx(r'\bindoorValue\(','stateNumber(')
    sub('''    const raw = st.attributes && st.attributes[attr];
    const v = Number(raw);
    if (raw === null || raw === undefined || raw === "" || !Number.isFinite(v)) continue;''','''    const v = readNumber(st.attributes && st.attributes[attr]);
    if (v === null) continue;''')
    sub('const num = (v) => (v === null || v === undefined || v === "" ? NaN : Number(v));','const num = (v) => readNumber(v) ?? NaN;')
    sub('const usable = (st) => st && st.state !== "unavailable" && st.state !== "unknown" ? st : null;','const usable = (st) => hasNoState(st) ? null : st;')
    sub('return !st || st.state === "unavailable" || st.state === "unknown" ? null','return hasNoState(st) ? null')
    rx(r'if \(!st \|\| st\.state === "unavailable" \|\| st\.state === "unknown"\)','if (hasNoState(st))')
    sub('if (st.state === "unavailable" || st.state === "unknown") {','if (hasNoState(st)) {')
    # the two readers of the input-problem twin
    sub('''  const st = planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX);
  if (hasNoState(st)) return "";
  // Every''','''  const a = inputProblemAttrs(plan);
  if (!a) return "";
  // Every''')
    sub('const n = ((st.attributes || {}).problems || []).length;','const n = (a.problems || []).length;')
    sub('''  const st = planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX);
  if (hasNoState(st)) return "";
  const a = st.attributes || {};''','''  const a = inputProblemAttrs(plan);
  if (!a) return "";''')
    before('function healthPillHtml(plan) {','''@@''')
    i=s.index('@@function healthPillHtml'); j=s.rfind('/**',0,i)
    s=s[:j]+'''/** The input-problem sensor's attributes, or null while it has no state. */
function inputProblemAttrs(plan) {
  const st = planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX);
  return hasNoState(st) ? null : st.attributes || {};
}

'''+s[j:].replace('@@function','function',1)
    rx(r'\b((?:p)\[field\]|v|r|fc\[hit\]\.price|min|index) !== undefined && \1 !== null',r'!isUnset(\1)')
    rx(r'(p\[field\]|\bv\b|\br\b|fc\[hit\]\.price|\bmin\b|\bindex\b) !== null && \1 !== undefined',r'!isUnset(\1)')
    rx(r'(this\.pickerChoice|\bchose\b|\bhistoryLeft\b|\banchorT\b) === (?:null \|\| \1 === undefined|undefined \|\| \1 === null)',r'isUnset(\1)')
    rx(r'\b(host|plan|this\.host\.plan|this\.plan|this)\.stateOf\(\s*\1\.resolveEntity\(([^()]+)\)\s*\)',r'planState(\1, \2)')
    sub('const planState = (plan, kind) => planState(plan, kind);','const planState = (plan, kind) => plan.stateOf(plan.resolveEntity(kind));')
    rx(r'(?<!=> )\b(plan|this\.host\.plan|this\.plan|this)\.attrRaw\("setup_topology", null\)',r'setupTopology(\1)')
if "2" in parts:  # a gesture and its listener
    sub('''/** Stop a click inside the panel from reaching the card's expand handler. */
function stop(ev) {
  if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
}
''','''/** Stop a click inside the panel from reaching the card's expand handler. */
function stop(ev) {
  if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
}

/** A gesture the card has answered: no browser default, no outer handler. */
function consume(ev) {
  @@CONSUME@@
}

/** The keys that press a button: Enter and Space. */
const isPressKey = (ev) => ev.key === "Enter" || ev.key === " ";

/** Every element `sel` finds under `root` answers `type` with `handler`. */
function listen(root, sel, type, handler) {
  root.querySelectorAll(sel).forEach((el) => el.addEventListener(type, handler));
}

/** Every native button `sel` finds: its click stays inside the panel and runs
 * `run(button, ev)`, whose promise the click returns. */
function onButton(root, sel, run) {
  root.querySelectorAll(sel).forEach((el) =>
    el.addEventListener("click", (ev) => { stop(ev); return run(el, ev); }));
}

/** A drawn element that acts as a button: a click, Enter and Space run
 * `run(ev, viaKeyboard)`, and none of them reaches the card. */
function onPress(el, run) {
  el.addEventListener("click", (ev) => { stop(ev); run(ev, false); });
  el.addEventListener("keydown", (ev) => {
    if (!isPressKey(ev)) return;
    consume(ev);
    run(ev, true);
  });
}

/** A form field inside the panel: its click stays there, a change is an edit. */
function onField(root, sel, onEdit) {
  listen(root, sel, "click", stop);
  listen(root, sel, "change", onEdit);
}
''')
    rx(r'if \(ev\.preventDefault\) ev\.preventDefault\(\);\n\s*stop\(ev\);','consume(ev);')
    # Escape: stop first, then the default
    rx(r'stop\(ev\);\n(\s*(?://[^\n]*\n\s*)*)if \(ev\.preventDefault\) ev\.preventDefault\(\);',lambda m:(m.group(1).strip()+"\n      " if m.group(1).strip() else "")+'consume(ev);')
    rx(r'if \(ev && typeof ev\.stopPropagation === "function"\) ev\.stopPropagation\(\);\n(?!\})','stop(ev);\n')
    sub('@@CONSUME@@','if (ev.preventDefault) ev.preventDefault();\n  stop(ev);')
    sub('''        stop(ev);
        const keys = String(''','''        const keys = String(''')
    sub('''      const toggle = (ev) => {''','''      onPress(fold, (ev) => {''')
    sub('''        this.host.render();
      };
      fold.addEventListener("click", toggle);
      fold.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        if (ev.preventDefault) ev.preventDefault();
        toggle(ev);
      });''','''        this.host.render();
      });''')
    sub('''      const follow = (ev) => {
        stop(ev);
        openHaLink(this.host, "options", null);
      };
      btn.addEventListener("click", follow);
      btn.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        if (ev.preventDefault) ev.preventDefault();
        follow(ev);
      });''','''      onPress(btn, () => openHaLink(this.host, "options", null));''')
    sub('''      hit.addEventListener("click", (ev) => {
        ev.stopPropagation();
        openPicker(ev.currentTarget.dataset.key, false);
      });
      // The hits are focusable buttons (role="button"), so Enter and Space
      // must do what a click does.
      hit.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        consume(ev);
        openPicker(ev.currentTarget.dataset.key, true);
      });''','''      // The hits are focusable buttons (role="button"), so Enter and Space
      // must do what a click does.
      onPress(hit, (ev, viaKeyboard) =>
        openPicker(ev.currentTarget.dataset.key, viaKeyboard));''')
    sub('''      scoreStat.addEventListener("click", (ev) => {
        ev.stopPropagation();
        this._scoreOpen = !this._scoreOpen;
        this._render();
      });
      scoreStat.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        ev.preventDefault();
        ev.stopPropagation();
        this._scoreOpen''','''      onPress(scoreStat, () => {
        this._scoreOpen''')
    sub('''        key === "Enter" || key === " " || key === "ContextMenu";''','''        isPressKey(ev) || key === "ContextMenu";''')
    sub('''      if (ev.key !== "Enter" && ev.key !== " " &&
          ev.key''','''      if (!isPressKey(ev) &&
          ev.key''')
    sub('''if (ev.key === "Enter" || ev.key === " ") {''','if (isPressKey(ev)) {')
    # buttons
    for v,sel,body in (("pin","wi-pin","this.apply()"),("auto","wi-auto","this.clear()"),("tidy","layout-tidy","this.tidy()")):
        sub(f'''    const {v} = root.querySelector(".{sel}");
    if ({v}) {{
      {v}.addEventListener("click", (ev) => {{
        stop(ev);
        {body};
      }});
    }}
''',f'''    onButton(root, ".{sel}", () => {body});
''')
    # the lit tank and plumbing buttons carry the same class, so the button gets a mark of its own (the ruling on decision A)
    sub('''<button type="button" class="layout-edit-toggle${active ? " on" : ""}"
''','''<button type="button" class="layout-edit-toggle${active ? " on" : ""}" data-layout-edit="1"
''')
    sub('''    const toggle = root.querySelector(".layout-edit-toggle");
    if (toggle) {
      toggle.addEventListener("click", (ev) => {
        stop(ev);
        this.toggle();
      });
    }
''','''    // Its own mark: a lit tank or plumbing button wears the same class.
    onButton(root, "[data-layout-edit]", () => this.toggle());
''')
    sub('''    const revert = root.querySelector(".wi-revert");
    if (revert) {
      revert.addEventListener("click", (ev) => {
        stop(ev);
        this.reset();
        this.host.render();
      });
    }
''','''    onButton(root, ".wi-revert", () => {
      this.reset();
      this.host.render();
    });
''')
    sub('''    const save = root.querySelector(".layout-save");
    if (save) {
      // Returns the promise so a caller (and the tests) can await the call.
      save.addEventListener("click", (ev) => {
        stop(ev);
        return this.save();
      });
    }
''','''    // Returns the promise so a caller (and the tests) can await the call.
    onButton(root, ".layout-save", () => this.save());
''')
    sub('''    const undo = root.querySelector(".layout-undo");
    if (undo) {
      // A plain <button>, so the browser already turns Enter and Space into
      // this same click; nothing keyboard-specific is needed here.
      undo.addEventListener("click", (ev) => {
        stop(ev);
        this.undo();
      });
    }
''','''    // A plain <button>, so the browser already turns Enter and Space into
    // this same click; nothing keyboard-specific is needed here.
    onButton(root, ".layout-undo", () => this.undo());
''')
    sub('''    const viewReset = root.querySelector(".wi-viewreset");
    if (viewReset) viewReset.addEventListener("click", () => this.host.view.reset());
''','''    listen(root, ".wi-viewreset", "click", () => this.host.view.reset());
''')
    # the what-if panel
    sub('''    root.querySelectorAll("input[type=time]").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onSlotEdit);
    });
''','''    onField(root, "input[type=time]", this.onSlotEdit);
''')
    sub('''    root.querySelectorAll(".wi-quiet-days, .wi-quiet-action").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onSlotEdit);
    });
    const frac = root.querySelector(".wi-quiet-frac");
    if (frac) {
      frac.addEventListener("click", stop);
      frac.addEventListener("change", this.onSlotEdit);
    }
''','''    onField(root, ".wi-quiet-days, .wi-quiet-action", this.onSlotEdit);
    onField(root, ".wi-quiet-frac", this.onSlotEdit);
''')
    sub('''    root.querySelectorAll(".wi-wood-start, .wi-wood-end, .wi-wood-liters").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onWoodEdit);
    });
''','''    onField(root, ".wi-wood-start, .wi-wood-end, .wi-wood-liters", this.onWoodEdit);
''')
    for v,sel,h in (("add","wi-add","onAddWindow"),("addQuiet","wi-add-quiet","onAddQuietWindow"),("addWood","wi-add-wood","onAddWood"),("apply","wi-apply","onApplySlots"),("save","wi-save","onSaveSchedule"),("reset","wi-reset","onReset")):
        sub(f'''    const {v} = root.querySelector(".{sel}");
    if ({v}) {v}.addEventListener("click", this.{h});
''',f'''    listen(root, ".{sel}", "click", this.{h});
''')
    for sel,h in (("wi-quiet-remove","onRemoveQuietWindow"),("wi-remove-wood","onRemoveWood"),("wi-remove","onRemoveWindow")):
        sub(f'''    root
      .querySelectorAll(".{sel}")
      .forEach((el) => el.addEventListener("click", this.{h}));
''',f'''    listen(root, ".{sel}", "click", this.{h});
''')
    # the sites the rule search found (proto/rules.py)
    s=s.replace('(ev) => ev.stopPropagation()','stop').replace('ev.stopPropagation();\n','stop(ev);\n')
    sub('function stop(ev) {\n  if (ev && typeof ev.stopPropagation === "function") stop(ev);\n','function stop(ev) {\n  if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();\n')
    sub('''    const wire = (sel, fn) =>
      root.querySelectorAll(sel).forEach((el) =>
        el.addEventListener("click", (ev) => {
          stop(ev);
          fn();
        })
      );
    wire(".vc-in", () => this.zoom(1 / VIEW_ZOOM_STEP, null));
    wire(".vc-out", () => this.zoom(VIEW_ZOOM_STEP, null));
    wire(".vc-reset", () => this.reset());
''','''    onButton(root, ".vc-in", () => this.zoom(1 / VIEW_ZOOM_STEP, null));
    onButton(root, ".vc-out", () => this.zoom(VIEW_ZOOM_STEP, null));
    onButton(root, ".vc-reset", () => this.reset());
''')
    sub('''    root
      .querySelectorAll(".chip")
      .forEach((el) => {
        el.addEventListener("click", this.onChipClick);
        el.addEventListener("focus", this.onChipFocus);
      });
''','''    listen(root, ".chip", "click", this.onChipClick);
    listen(root, ".chip", "focus", this.onChipFocus);
''')
    sub('''      root.querySelectorAll(sel).forEach((slider) => {
        slider.addEventListener("input", this.onInput);
        slider.addEventListener("click", stop);
      });
''','''      listen(root, sel, "input", this.onInput);
      listen(root, sel, "click", stop);
''')
    sub('''    for (const strip of root.querySelectorAll(".boost-strip")) {
      strip.addEventListener("click", stop);
    }
    for (const btn of [...root.querySelectorAll(".boost-pill"), ...root.querySelectorAll(".boost-act")]) {
      btn.addEventListener("click", (ev) => {
        stop(ev);
        const start''','''    listen(root, ".boost-strip", "click", stop);
    const pressed = (btn) => {
@@BOOST
        const start''')
    block("@@BOOST\n","\n      });\n    }\n","",'''
    };
    onButton(root, ".boost-pill", pressed);
    onButton(root, ".boost-act", pressed);
''')
    block('''  for (const row of root.querySelectorAll(".fact-row")) {
    row.addEventListener("click", (ev) => {
      stop(ev);
''',"\n    });\n  }\n",'''  onButton(root, ".fact-row", (row, ev) => {
''',"\n  });\n")
    block('''  for (const btn of root.querySelectorAll(".fact-act")) {
    btn.addEventListener("click", async (ev) => {
      stop(ev);
''',"\n    });\n  }\n",'''  onButton(root, ".fact-act", async (btn, ev) => {
''',"\n  });\n")
    block('''    for (const tab of dlg.querySelectorAll(".dlg-tab")) {
      tab.addEventListener("click", (ev) => {
        stop(ev);
        const page = ev.currentTarget.dataset.page;
''',"\n      });\n    }\n",'''    onButton(dlg, ".dlg-tab", (tab) => {
      const { page } = tab.dataset;
''',"\n    });\n")
    block('''  dlg.querySelectorAll("[data-setup-view]").forEach((btn) => {
    btn.addEventListener("click", (ev) => {
      stop(ev);
''',"\n    });\n  });\n",'''  onButton(dlg, "[data-setup-view]", (btn) => {
''',"\n  });\n")
    block('''    root.querySelectorAll("[data-tank]").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        stop(ev);
''',"\n      });\n    });\n",'''    onButton(root, "[data-tank]", (btn) => {
''',"\n    });\n")
    block('''    for (const answer of root.querySelectorAll("[data-plumbing]")) {
      answer.addEventListener("click", (ev) => {
        stop(ev);
''',"\n      });\n    }\n",'''    onButton(root, "[data-plumbing]", (answer) => {
''',"\n    });\n")
    sub('''    for (const save of root.querySelectorAll(".plumbing-save")) save.addEventListener("click", (ev) => { stop(ev); return this.persistPlumbing(); });
''','''    onButton(root, ".plumbing-save", () => this.persistPlumbing());
''')
    block('''    const cancel = picker.querySelector(".sp-cancel");
    if (cancel) {
      cancel.addEventListener("click", (ev) => {
        stop(ev);
''',"\n      });\n    }\n",'''    onButton(picker, ".sp-cancel", () => {
''',"\n    });\n")
    sub("      const assign = async (ev) => {\n        stop(ev);\n","      const assign = async () => {\n")
    sub('      save.addEventListener("click", assign);\n','      onButton(picker, ".sp-save", assign);\n')
    sub('''          if (ev.key !== "Enter") return;
          if (ev.preventDefault) ev.preventDefault();
          assign(ev);
''','''          if (ev.key === "Enter") { consume(ev); assign(); }
''')
    sub("  const runAction = async (ev, cls, handler, busyText) => {\n    stop(ev);\n","  const runAction = async (cls, handler, busyText) => {\n")
    sub('    box.querySelector(`.${cls}`)?.addEventListener("click", (ev) => runAction(ev, cls, handler, busyText));','    onButton(box, `.${cls}`, () => runAction(cls, handler, busyText));')
    sub('    box.querySelector(".asst-apply")?.addEventListener("click", (ev) => runAction(ev, "asst-apply", async () => {','    onButton(box, ".asst-apply", () => runAction("asst-apply", async () => {')
    block('''  const btn = root && root.querySelector("[data-scenario-toggle]");
  if (!btn) return;
  btn.addEventListener("click", (ev) => {
    stop(ev);
''',"\n  });\n",'''  if (!root) return;
  onButton(root, "[data-scenario-toggle]", () => {
''',"\n  });\n")
    s=s.replace("onButton(root, \"[data-scenario-toggle]\", () => {\n  const","onButton(root, \"[data-scenario-toggle]\", () => {\n    const")
if "3" in parts:  # a schedule draft and the service call that writes it
    before('/** \'06:00-08:30, 17:00-22:00\' -> [{days','''/** A day selector's lower-case form, with the spellings of "daily" and
 * "weekend" folded; `daySelector` and `daysNamed` read the rest of it. */
function dayWord(selector) {
  const t = String(selector || "").trim().toLowerCase();
  if (!t || t === "everyday" || t === "all") return "daily";
  return t === "weekends" ? "weekend" : t;
}

''')
    sub('''  const t = String(token || "").trim().toLowerCase();
  if (!t || t === "daily" || t === "everyday" || t === "all") return "daily";
  if (t === "weekdays") return "weekdays";
  if (t === "weekend" || t === "weekends") return "weekend";
''','''  const t = dayWord(token);
  if (["daily", "weekdays", "weekend"].includes(t)) return t;
''')
    sub('''  const t = String(selector || "").trim().toLowerCase();
  if (!t || t === "daily" || t === "everyday" || t === "all") {
    return [0, 1, 2, 3, 4, 5, 6];
  }
''','''  const t = dayWord(selector);
  if (t === "daily") return [0, 1, 2, 3, 4, 5, 6];
''')
    sub('if (t === "weekend" || t === "weekends") return [5, 6];','if (t === "weekend") return [5, 6];')
    sub('''function quietServiceFields(draft) {
  const silent = formatWindows(
    (draft.quietWindows || []).filter((w) => w.action !== "off")
  );
  const off = formatWindows(
    (draft.quietWindows || []).filter((w) => w.action === "off")
  );
''','''function quietServiceFields(draft) {
  const { silent, off } = quietSpecs(draft);
''')
    k=s.index('function quietServiceFields(draft)'); j=s.rfind('/**',0,k) if s.rfind('/**',0,k)>s.rfind('\n}\n',0,k) else k
    s=s[:j]+'''/** The draft's quiet rows as the two specs the integration stores. */
function quietSpecs(draft) {
  const spec = (keep) => formatWindows((draft.quietWindows || []).filter(keep));
  return {
    silent: spec((w) => w.action !== "off"),
    off: spec((w) => w.action === "off"),
  };
}

/** Why a draft's windows cannot be sent, in words, or "" when they can. */
function windowProblemText(draft) {
  const untimed = (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null;
  const invalid = draft.dhwWindows.concat(draft.quietWindows || []).find(untimed);
  if (invalid) {
    return L("errors.invalid_window_time", { window: windowRange(invalid) });
  }
  const { silent, off } = quietSpecs(draft);
  const clash = quietOverlapProblem(silent, off, formatWindows(draft.dhwWindows));
  return clash ? quietOverlapText(clash) : "";
}

/** A windows spec as editor rows, a day's end shown as midnight. */
const windowRows = (spec) =>
  parseWindows(spec).map((w) => ({
    days: w.days,
    start: endOfDayAsMidnight(w.start),
    end: endOfDayAsMidnight(w.end),
  }));

/** True when Home Assistant can take a service call. */
const canCall = (hass) => !!hass && typeof hass.callService === "function";

/** The line `key` with a failed service call's reason in it; the older lines
 * name that place `{err}`, the advisor's `{error}`. */
function failedCall(hass, key, err) {
  const reason = serviceFailureText(hass, err);
  return L(key, { err: reason, error: reason });
}

'''+s[j:]
    sub('''    const invalid = draft.dhwWindows.find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    ) || (draft.quietWindows || []).find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    );
    if (invalid) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.invalid_window_time", {
        window: windowRange(invalid),
      });
      return;
    }
    const clash = quietOverlapProblem(
      formatWindows((draft.quietWindows || []).filter((w) => w.action !== "off")),
      formatWindows((draft.quietWindows || []).filter((w) => w.action === "off")),
      formatWindows(draft.dhwWindows)
    );
    if (clash) {
      out.className = "wi-result dearer";
      out.textContent = quietOverlapText(clash);
      return;
    }
''','''    const problem = windowProblemText(draft);
    if (problem) {
      out.className = "wi-result dearer";
      out.textContent = problem;
      return;
    }
''',2)
    sub('''    return parseWindows(spec).map((w) => ({
      days: w.days,
      start: endOfDayAsMidnight(w.start),
      end: endOfDayAsMidnight(w.end),
    }));''','''    return windowRows(spec);''')
    sub('''      parseWindows(spec).map((w) => ({
        days: w.days,
        start: endOfDayAsMidnight(w.start),
        end: endOfDayAsMidnight(w.end),
        action,
      }));''','''      windowRows(spec).map((w) => ({ ...w, action }));''')
    for name,edit,key in (("Window","onSlotEdit","dhwWindows"),("QuietWindow","onSlotEdit","quietWindows"),("Wood","onWoodEdit","woodSlots")):
        sub(f'''  onRemove{name}(ev) {{
    stop(ev);
    this.{edit}(ev);
    const index = Number(ev.currentTarget.getAttribute("data-index"));
    const draft = this.draft();
    if (Number.isFinite(index)) draft.{key}.splice(index, 1);
    this.host.renderForced();
  }}
''',('''  /** Drop the row a remove button names from the draft's `key` list, the
   * edits still in the fields read first by `edited`. */
  removeRow(ev, edited, key) {
    stop(ev);
    edited(ev);
    const index = Number(ev.currentTarget.getAttribute("data-index"));
    const rows = this.draft()[key];
    if (Number.isFinite(index)) rows.splice(index, 1);
    this.host.renderForced();
  }

''' if key=="dhwWindows" else "")+f'''  onRemove{name}(ev) {{
    this.removeRow(ev, (e) => this.{edit}(e), "{key}");
  }}
''')
    for h in ("this.host.hass","hass"):
        s=s.replace(f'if (!{h} || typeof {h}.callService !== "function")',f'if (!canCall({h}))')
    sub('if (!this.host.hass || !this.host.hass.callService) return;','if (!canCall(this.host.hass)) return;',2)
    sub('if (!out || !this.host.hass || typeof this.host.hass.callService !== "function") {','if (!out || !canCall(this.host.hass)) {')
    rx(r'\bL\(("errors\.[a-z_]+"), \{\s*err: serviceFailureText\(((?:this\.host\.)?hass), err\),?\s*\}\)',r'failedCall(\2, \1, err)')
    sub('L("setup.assistant_err", { err: serviceFailureText(host.hass, err) })','failedCall(host.hass, "setup.assistant_err", err)')
    sub('L("advisor.apply_failed", { error: serviceFailureText(host.hass, err) })','failedCall(host.hass, "advisor.apply_failed", err)',3)
    sub('''    const call =
      hass && typeof hass.callService === "function"
        ? hass.callService.bind(hass)
        : null;''','''    const call = canCall(hass) ? hass.callService.bind(hass) : null;''')
if "4" in parts:  # the document, a date, a line, an edit in hand
    before('const _coarsePointer = () => {','''/** Whether a media query holds; false where there is no browser to ask. */
function mediaMatches(query) {
  try {
    return !!(
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia(query).matches
    );
  } catch (err) {
    return false;
  }
}
''')
    for n,q in (("_coarsePointer","(pointer: coarse)"),("_reducedMotion","(prefers-reduced-motion: reduce)")):
        sub(f'''const {n} = () => {{
  try {{
    return !!(
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("{q}").matches
    );
  }} catch (err) {{
    return false;
  }}
}};''',f'const {n} = () => mediaMatches("{q}");')
    k=s.index('function fmtExpiry(when)'); j=s.rfind('/**',0,k)
    s=s[:j]+'''/** Whether two dates fall on one calendar day, in the browser's zone. */
const sameDay = (a, b) => a.toDateString() === b.toDateString();

'''+s[j:]
    sub('''  const sameDay =
    when.getFullYear() === today.getFullYear() &&
    when.getMonth() === today.getMonth() &&
    when.getDate() === today.getDate();
  if (sameDay) return time;''','''  if (sameDay(when, today)) return time;''')
    sub('''  const isTomorrow =
    when.getFullYear() === tomorrow.getFullYear() &&
    when.getMonth() === tomorrow.getMonth() &&
    when.getDate() === tomorrow.getDate();
  if (isTomorrow) return''','''  if (sameDay(when, tomorrow)) return''')
    k=s.index('/** A temperature for prose: no trailing')
    s=s[:k]+'''/** When a pinned plan ends, in words, or "" with no readable expiry. */
function expiryText(stamp) {
  const until = stamp ? new Date(stamp) : null;
  return until && !Number.isNaN(until.getTime()) ? fmtExpiry(until) : "";
}

/** The "until ..." a pinned plan's messages end with, or "" with no expiry. */
function untilSuffix(stamp) {
  const expiry = expiryText(stamp);
  return expiry ? L("slots.until_suffix", { expiry }) : "";
}

'''+s[k:]
    sub('''        const until = applied && applied.expires_at
          ? new Date(applied.expires_at)
          : null;
        const when =
          until && !Number.isNaN(until.getTime())
            ? L("slots.until_suffix", { expiry: fmtExpiry(until) })
            : "";
''','''        const when = untilSuffix(applied && applied.expires_at);
''')
    rx(r'''    const until = info\.expires_at \? new Date\(info\.expires_at\) : null;
    const when =
      until && !Number\.isNaN\(until\.getTime\(\)\)
        \? L\("slots\.until_suffix", \{ expiry: fmtExpiry\(until\) \}\)
        : "";
''','''    const when = untilSuffix(info.expires_at);
''',1)
    rx(r'this\.host\.shadowRoot && this\.host\.shadowRoot\.querySelector\(\s*("[^"]+"|`[^`]+`)\s*\)',r'inCard(this.host, \1)')
    before('function setupWidthPx(host) {','@@')
    i=s.index('@@function setupWidthPx'); j=s.rfind('/**',0,i)
    s=s[:j]+'''/** The first element `sel` finds in a card's own markup, or null. */
const inCard = (host, sel) =>
  (host && host.shadowRoot ? host.shadowRoot.querySelector(sel) : null);

'''+s[j:].replace('@@function','function',1)
    sub('''  const root = host && host.shadowRoot;
  const svg = root && root.querySelector(".setup-svg");
''','''  const svg = inCard(host, ".setup-svg");
''')
    sub('''    const root = this.host.shadowRoot;
    const svg = root && root.querySelector(".setup-svg");
''','''    const svg = inCard(this.host, ".setup-svg");
''')
    sub('''function steppedLine(pts) {
  let d = `M ${pathPoint(pts[0])}`;
  for (let i = 1; i < pts.length; i++) {
    d += ` L ${pathPoint({ x: pts[i].x, y: pts[i - 1].y })}`;
    d += ` L ${pathPoint(pts[i])}`;
  }
  return d;
}
''','''/** Straight strokes through `pts`, as path data. */
const straightLine = (pts) => `M ${pts.map(pathPoint).join(" L ")}`;

/** Each value held until the next point's time, then stepped. */
function steppedLine(pts) {
  return straightLine(pts.flatMap((p, i) =>
    (i ? [{ x: p.x, y: pts[i - 1].y }, p] : [p])));
}
''')
    sub('''  if (pts.length < 3) {
    let d = `M ${pathPoint(pts[0])}`;
    for (let i = 1; i < pts.length; i++) d += ` L ${pathPoint(pts[i])}`;
    return d;
  }
''','''  if (pts.length < 3) return straightLine(pts);
''')
    before('function layoutPolylinesCross(','''/** A polyline's segments, as pairs of points. */
const layoutSegments = (pts) => pts.slice(1).map((p, i) => [pts[i], p]);

''')
    a=s.index('function layoutPolylinesCross('); b=s.index('function layoutSegHitsRect(')
    s=s[:a]+'''function layoutPolylinesCross(ptsA, ptsB) {
  return layoutSegments(ptsA).some(([a0, a1]) =>
    layoutSegments(ptsB).some(([b0, b1]) =>
      layoutSegCross(a0.x, a0.y, a1.x, a1.y, b0.x, b0.y, b1.x, b1.y)));
}

'''+s[b:]
    a=s.index('function layoutPolylineHitsRect('); b=s.index('\n}\n',s.index('function layoutPolylineLength('))+3
    s=s[:a]+'''function layoutPolylineHitsRect(pts, box) {
  return layoutSegments(pts).some(([a, b]) =>
    layoutSegHitsRect(a.x, a.y, b.x, b.y, box.x, box.y, box.w, box.h));
}

function layoutPolylineLength(pts) {
  return layoutSegments(pts).reduce(
    (len, [a, b]) => len + Math.hypot(b.x - a.x, b.y - a.y), 0);
}
'''+s[b:]
    # the layout editor's open edit
    before('''  /** True when there is an edit worth writing''','''  /** The edit in progress, or null while the editor is closed. */
  openEdit() {
    return this.edit && this.edit.active ? this.edit : null;
  }

''')
    sub('return !!(ed && ed.active && ed.match && ed.dirty);','return !!(ed && ed.match && ed.dirty);')
    sub('return !!(ed && ed.active && ed.dirty && ed.baseline);','return !!(ed && ed.dirty && ed.baseline);')
    rx(r'(saveable|undoable)\(\) \{\n    const ed = this\.edit;',r'\1() {\n    const ed = this.openEdit();',2)
    rx(r'const ed = this\.edit;\n    if \(!ed \|\| !ed\.active \|\| !ed\.drag\) return;','const ed = this.openEdit();\n    if (!ed || !ed.drag) return;',2)
    rx(r'const ed = this\.edit;\n    if \(!ed \|\| !ed\.active\) return;','const ed = this.openEdit();\n    if (!ed) return;')
    sub('''      const focusedPlace =
        active && canvas.contains(active) ? (active.dataset || {}).place : null;
      const focusedEdge =
        active && canvas.contains(active) ? (active.dataset || {}).edge : null;
''','''      const { place: focusedPlace, edge: focusedEdge } =
        (active && canvas.contains(active) && active.dataset) || {};
''')
    sub('''    const nameOf = (id) => {
      const st = states[id];
      return (st && st.attributes && st.attributes.friendly_name) || id;
    };
''','''    const attrOf = (id, name) => ((states[id] || {}).attributes || {})[name];
    const nameOf = (id) => attrOf(id, "friendly_name") || id;
''')
    sub('''    const classOf = (id) => {
      const st = states[id];
      return (st && st.attributes && st.attributes.device_class) || "";
    };
''','''    const classOf = (id) => attrOf(id, "device_class") || "";
''')
    n=rx(r'!id\.startsWith\("sensor\."\) \|\| !id\.endsWith\((cand|form)\)',r'!isSensorNamed(id, \1)',2)
    before('/** The line a failed service call shows','''/** Whether an entity id is a sensor's and ends in `suffix`. */
const isSensorNamed = (id, suffix) =>
  id.startsWith("sensor.") && id.endsWith(suffix);

''')
    # the sites the rule search found (proto/rules.py)
    sub('''    const until = manual.expires_at ? new Date(manual.expires_at) : null;
    const known = !!until && !Number.isNaN(until.getTime());
''','''    const time = expiryText(manual.expires_at);
''')
    sub('text: known ? L("status.manual", { time: fmtExpiry(until) }) : L("status.manual_open")','text: time ? L("status.manual", { time }) : L("status.manual_open")')
    sub('    const until = p.frozen_until ? new Date(p.frozen_until) : null;','    const until = expiryText(p.frozen_until);')
    sub('until && !isNaN(until) ? L("health.learner_frozen", { time: fmtExpiry(until) })','until ? L("health.learner_frozen", { time: until })')
    sub('return !!(this.edit && this.edit.active);','return !!this.openEdit();')
    rx(r'this\.host\.shadowRoot\.querySelector\(',r'inCard(this.host, ')
    sub('const segs = pts.slice(1).map((p, i) => [pts[i], p]);','const segs = layoutSegments(pts);')
    sub('(paths[id] || []).slice(1).map((p, i) => [paths[id][i], p])','layoutSegments(paths[id] || [])')
    sub('const runs = pts.slice(1).map((b, i) => ({ a: pts[i], b, len: ptDist(pts[i], b) }));','const runs = layoutSegments(pts).map(([a, b]) => ({ a, b, len: ptDist(a, b) }));')
    rx(r'\(plant\.templates \|\| \{\}\)\.coupling\b','tankCoupling(plant)',6)
    before('function processCouple(','@@')
    i=s.index('@@function processCouple'); j=s.rfind('/**',0,i)
    s=s[:j]+'''/** The published answers of a two-tank plant's coupling; undefined with one tank. */
const tankCoupling = (plant) => (plant.templates || {}).coupling;

'''+s[j:].replace('@@function','function',1)
open(p,"w").write(s)
for b in bad: print("MISS got/want",b)
print("parts",parts,"misses",len(bad),"lines",s.count("\n"))
