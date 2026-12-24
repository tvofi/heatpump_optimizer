"""mutants.py <prototype card.js> <payload.json> <tree>...: one wrong owner at a time under tests/card.mjs, one per tree at once.
Each tree is a scratch checkout whose card file this overwrites. KILLED: the suite fails; SURVIVED: the fixer owes a pin."""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
M = [  # part, owner, old, new
 (1, "isUnset: undefined is set", "v === null || v === undefined;\n\n/** A published value as", "v === null;\n\n/** A published value as"),
 (1, "readNumber: '' reads 0", 'if (isUnset(raw) || raw === "") return null;', "if (isUnset(raw)) return null;"),
 (1, "hasNoState: unknown is live", '!st || st.state === "unavailable" || st.state === "unknown";', '!st || st.state === "unavailable";'),
 (1, "hasNoState: unavailable is live", '!st || st.state === "unavailable" || st.state === "unknown";', '!st || st.state === "unknown";'),
 (1, "stateNumber: NaN passes", "  const n = Number(st.state);\n  return Number.isFinite(n) ? n : null;", "  const n = Number(st.state);\n  return n;"),
 (1, "planState: always space", "plan.stateOf(plan.resolveEntity(kind));", 'plan.stateOf(plan.resolveEntity("space"));'),
 (1, "setupTopology: never", 'plan.attrRaw("setup_topology", null);', "null;"),
 (1, "inputProblemAttrs: never", "return hasNoState(st) ? null : st.attributes || {};\n}\n\n/**", "return null;\n}\n\n/**"),
 (2, "consume: default kept", "  if (ev.preventDefault) ev.preventDefault();\n  stop(ev);", "  stop(ev);"),
 (2, "consume: propagates", "  if (ev.preventDefault) ev.preventDefault();\n  stop(ev);", "  if (ev.preventDefault) ev.preventDefault();"),
 (2, "isPressKey: no Space", 'ev.key === "Enter" || ev.key === " ";', 'ev.key === "Enter";'),
 (2, "onButton: propagates", '(ev) => { stop(ev); return run(el, ev); }', '(ev) => { return run(el, ev); }'),
 (2, "onButton: promise dropped", '(ev) => { stop(ev); return run(el, ev); }', '(ev) => { stop(ev); run(el, ev); }'),
 (2, "onPress: click propagates", '(ev) => { stop(ev); run(ev, false); });', '(ev) => { run(ev, false); });'),
 (2, "onPress: click says keyboard", 'run(ev, false);', 'run(ev, true);'),
 (2, "onPress: key says click", 'run(ev, true);', 'run(ev, false);'),
 (2, "onField: click propagates", '  listen(root, sel, "click", stop);\n', ''),
 (2, "onField: change unheard", '  listen(root, sel, "change", onEdit);\n', ''),
 (3, "dayWord: 'all' unread", 't === "everyday" || t === "all"', 't === "everyday"'),
 (3, "dayWord: 'weekends' unread", 'return t === "weekends" ? "weekend" : t;', 'return t;'),
 (3, "quietSpecs: off rows in both", 'spec((w) => w.action !== "off")', 'spec(() => true)'),
 (3, "windowProblemText: quiet rows skipped", "draft.dhwWindows.concat(draft.quietWindows || []).find(untimed)", "draft.dhwWindows.find(untimed)"),
 (3, "windowProblemText: end time skipped", "hourOf(w.start, null) === null || hourOf(w.end, null) === null;", "hourOf(w.start, null) === null;"),
 (3, "windowProblemText: overlap passes", 'return clash ? quietOverlapText(clash) : "";', 'return "";'),
 (3, "windowRows: end not midnight", "    end: endOfDayAsMidnight(w.end),\n  }));", "    end: w.end,\n  }));"),
 (3, "removeRow: edits not read first", "    edited(ev);\n", ""),
 (3, "removeRow: wrong count", "rows.splice(index, 1)", "rows.splice(index, 2)"),
 (3, "canCall: always", '!!hass && typeof hass.callService === "function";', "true;"),
 (3, "failedCall: reason lost", "const reason = serviceFailureText(hass, err);", 'const reason = "";'),
 (4, "mediaMatches: inverted", "return !!(\n      typeof window", "return !(\n      typeof window"),
 (4, "mediaMatches: throws through", "  } catch (err) {\n    return false;\n  }\n}\nconst _coarse", "  } catch (err) {\n    throw err;\n  }\n}\nconst _coarse"),
 (4, "sameDay: any day", "a.toDateString() === b.toDateString();", "true;"),
 (4, "sameDay: no day", "a.toDateString() === b.toDateString();", "false;"),
 (4, "untilSuffix: invalid date shown", "return until && !Number.isNaN(until.getTime()) ?", "return until ?"),
 (4, "untilSuffix: never", 'const until = stamp ? new Date(stamp) : null;', 'const until = null;'),
 (2, "toggle: bound by the shared class", 'onButton(root, "[data-layout-edit]"', 'onButton(root, ".layout-edit-toggle"'),
 (4, "tankCoupling: never", "=> (plant.templates || {}).coupling;", "=> undefined;"),
 (4, "inCard: never", "(host && host.shadowRoot ? host.shadowRoot.querySelector(sel) : null);", "null;"),
 (4, "straightLine: point lost", 'pts.map(pathPoint)', 'pts.slice(1).map(pathPoint)'),
 (4, "layoutSegments: last lost", "pts.slice(1).map((p, i) => [pts[i], p]);", "pts.slice(1, -1).map((p, i) => [pts[i], p]);"),
 (4, "openEdit: closed counts as open", "return this.edit && this.edit.active ? this.edit : null;", "return this.edit;"),
 (4, "isSensorNamed: any domain", 'id.startsWith("sensor.") && id.endsWith(suffix);', "id.endsWith(suffix);"),
]
src = Path(sys.argv[1]).read_text(); trees = Queue(); [trees.put(Path(t)) for t in sys.argv[3:]]
def run(m):
    part, name, old, new = m
    if m[2] is not None and src.count(old) != 1: return (part, name, f"BAD-PATTERN x{src.count(old)}", "")
    t = trees.get()
    try:
        (t / CARD).write_text(src if old is None else src.replace(old, new))
        env = {**os.environ, "HPO_PLANDATA": sys.argv[2], "PYTHONPATH": str(t / "tests/hastub")}
        s = time.time(); p = subprocess.Popen(["node", "tests/card.mjs"], cwd=t, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        first, oks = "", 0  # stop at the first failing check: what kills it, not how many
        for l in p.stdout:
            oks += l.startswith("  ok")
            if l.lstrip().startswith("FAIL") or re.match(r"(\w*Error)\b", l): first = l.strip()[:120]; p.kill(); break
        rc = p.wait()
        return (part, name, "KILLED" if first or rc else "SURVIVED", f"after {oks} ok, {time.time()-s:.0f}s: {first}")
    finally: trees.put(t)
rows = []
with ThreadPoolExecutor(len(sys.argv) - 3) as ex:
    for r in ex.map(run, ([(0, "NULL: unmutated prototype", None, None)] + M)[int(os.environ.get("FROM", 0)):]): rows.append(r); print(*r, sep=" | ", flush=True)
print("RESULT mutants", len(M), "killed", sum(r[2] == "KILLED" for r in rows), "survived", sum(r[2] == "SURVIVED" for r in rows if r[0]), "bad", sum("BAD" in r[2] for r in rows))
