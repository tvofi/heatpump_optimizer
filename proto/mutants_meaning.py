"""mutants_meaning.py PROTOTYPE [NAME..]: a wrong owner for each rule meaning.py gives one, under today's tests/card.mjs. Run in the checkout.
Four at a time, each in its own worktree and stopped at its first FAIL. A mutant that survives names a check the pull request owes."""
import concurrent.futures as cf, os, re, subprocess, sys, tempfile
s = open(sys.argv[1]).read(); P = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
M = {
 "callOwn never asks for the answer": ("...(answer ? [undefined, false, true] : [])", "...[]"),
 "say drops the tone": ("out.className = `wi-result${tone && ` ${tone}`}`;", 'out.className = "wi-result";'),
 "layout save leaves the editor open": ("ed.match.label, () => { this.edit = null; });", "ed.match.label);"),
 "layout save closes the editor on a refusal": ("      onSaved();\n      // The write reloads", "      // The write reloads", "    const hass = this.host.hass;\n    if (!canCall(hass)) return;\n    try {\n      await callOwn(hass, \"apply_topology\"", "    const hass = this.host.hass;\n    if (!canCall(hass)) return;\n    onSaved();\n    try {\n      await callOwn(hass, \"apply_topology\""),
 "showNote writes nothing": ('    if (line) line.textContent = this.note || "";', ""),
 "advisor send swallows the refusal": ('      note(failedCall(host.hass, "advisor.apply_failed", err));', ""),
 "advisor send says nothing on success": ("      note(done);\n", ""),
 "storedText is always empty": ('typeof localStorage !== "undefined" ? localStorage.getItem(key) : null', "null"),
 "storedText lets a refusing browser throw": ("  try {\n    return typeof localStorage", "  {\n    return typeof localStorage", ": null;\n  } catch (_err) { return null; }", ": null;\n  }"),
 "storeText lets a full browser throw": ('  try {\n    if (typeof localStorage !== "undefined") localStorage.setItem(key, text);\n  } catch (_err) { /* nothing to keep it in */ }', '  if (typeof localStorage !== "undefined") localStorage.setItem(key, text);'),
 "goTo keeps the scroll": ("    this.page = page;\n    this.scroll = 0;\n", "    this.page = page;\n"),
 "attrsOf is always empty": ("(st && st.attributes) || {}", "{}"),
 "optimizerMode reads nothing": ('attrsOf(planTwin(plan, "switch", "_optimizer_active")).mode', "undefined"),
 "unread ignores a restored state": ("!st || attrsOf(st).restored === true", "!st"),
 "away: the return time is the switch": ('back: ["datetime.heat_pump_optimizer_away_return", "datetime.", "_away_return"]', 'back: ["switch.heat_pump_optimizer_away", "switch.", "_away"]'),
 "derivedStatId ignores the older suffix": ("[suffix].concat(LEGACY_STAT_SUFFIXES[suffix] || [])", "[suffix]"),
 "statEntity derives from a plan sensor that is not there": ("(planId) => planId && states[planId]", "Boolean"),
 "metered ignores the unit": ("(PROCESS_FLOW_UNITS[read.unit(key)] || 1 / 60)", "(1 / 60)"),
 "clampNum has no upper end": ("v < lo ? lo : v > hi ? hi : v", "v < lo ? lo : v"),
 "isDrawn ignores the legend": ("(s) => s.visible && s.hasData", "(s) => s.hasData"),
 "RUNNING_KW is 0": ("const RUNNING_KW = 0.05;", "const RUNNING_KW = 0;"),
 "PLAN_STEP_MS is an hour": ("const PLAN_STEP_MS = 15 * 60000;", "const PLAN_STEP_MS = 60 * 60000;"),
 "processDegrees does not round": ("const processDegrees = (v) => fmtTemp(Math.round(v * 10) / 10);", "const processDegrees = (v) => fmtTemp(v);"),
 "touches counts ends that only meet": ("run.end > lo && run.start < hi,", "run.end >= lo && run.start <= hi,"),
 "hitSize never grows": ("unitsPerPx > 0 ? Math.max(size, _targetMinPx() * unitsPerPx) : size", "size"),
 "_shareLeft runs the other way": ("(win.end - now) / (win.end - win.start), 0, 1", "(now - win.start) / (win.end - win.start), 0, 1"),
 "gradeText drops the reason": ("`— ${reason}`", "`—`"),
 "dayList takes anything": ("/^[a-z]{2}(?:[-,][a-z]{2})*$/.test(list) ? list : null", "list"),
 "windowIn reads no start": ('start: said("start", "00:00")', 'start: "00:00"'),
 "removeWindowHtml names row 0": ('data-index="${i}"\n                    title="${esc(L("whatif.remove"))}"', 'data-index="0"\n                    title="${esc(L("whatif.remove"))}"'),
 "isEntityId takes any text": ('typeof v === "string" && v.includes(".")', 'typeof v === "string"'),
 "CONFIRM_LAPSE_MS never lapses": ("const CONFIRM_LAPSE_MS = 8000;", "const CONFIRM_LAPSE_MS = 2 ** 30;"),
}
want = sys.argv[2:]
def one(kv):
    i, (name, pairs) = kv; d = os.path.join(tempfile.gettempdir(), f"card-meaning-{i % 4}-{i}"); t = s
    for a, b in zip(pairs[::2], pairs[1::2]):
        if t.count(a) != 1: return f"BAD ANCHOR {name}: {t.count(a)}"
        t = t.replace(a, b)
    subprocess.run(["git", "worktree", "add", "-q", "--detach", d, "HEAD"], check=False)
    open(f"{d}/{P}", "w").write(t)
    r = subprocess.Popen(["node", "tests/card.mjs"], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    last = first = ""
    for line in r.stdout:
        if line.strip(): last = line.strip()
        if re.match(r"\s*FAIL", line): first = last; r.kill(); break
    r.wait()
    subprocess.run(["git", "worktree", "remove", "--force", d], check=False)
    return f"{'killed  ' if r.returncode else 'SURVIVED'} {name}" + (f" | {(first or last)[:110]}" if r.returncode else "")
if __name__ == "__main__":
    jobs = [x for x in enumerate(M.items()) if not want or x[1][0] in want]
    with cf.ThreadPoolExecutor(4) as ex:
        for done in cf.as_completed([ex.submit(one, j) for j in jobs]): print(done.result(), flush=True)
