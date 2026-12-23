#!/usr/bin/env python3
"""Write LEDGER.tsv: one row per text_ledger D6 unit of sv.json and RELEASE_NOTES.md, verdicts taken from executed checks.

Metric: units by verdict. Run from the export root:
  REPO=<full clone> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/ledger.py
then `python3 tools/audit/text_ledger.py check --dim D6 --plant <LEDGER.tsv> custom_components/heatpump_optimizer/translations/sv.json RELEASE_NOTES.md`.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import collections, json, re, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), "tools/audit"]
import rn_checks as R, rn_history as H, run_checks as C, sv_units as U
import text_ledger as T
RC = "run_checks.py"

def no_action(sec):
    """tag -> (removed option keys, minimum Home Assistant before, after) for every release."""
    tag, _, body = sec
    prev = re.search(r"since (v[\d.]+\d)", "\n".join(l for _, l in body))[1]
    ha = lambda t: json.loads(R.git("show", f"{t}:hacs.json").stdout).get("homeassistant")
    return tag, (sorted(H.keys(prev)[0] - H.keys(tag)[0]), ha(prev), ha(tag))

def clean(s): return " ".join(str(s).split()) or "-"

def main():
    parts = sorted(p.stem[4:] for p in (HERE / "checks").glob("part*.py"))
    with ProcessPoolExecutor(4) as ex: got = dict(zip(parts, ex.map(C.run, parts)))
    sv = {}
    for n in parts:
        if n != "8":
            for h, v in got[n].items(): sv.setdefault(h, (n, *v))
    rows = []
    def add(uid, line, cmd, res, verdict, truth):
        kind = "no-claim" if verdict == "no-claim" else "claim"
        rows.append([uid, str(line), kind, clean(cmd) if kind == "claim" else "-", clean(res) if kind == "claim" else "-",
                     "-" if kind == "no-claim" else verdict, clean(truth) if kind == "claim" and verdict != "true" else "-"])
    for u in U.units():
        n, v, note = sv.get(u["h"], ("-", "missing", "no check"))
        if v in ("error", "missing"): v = "unverifiable"
        add(u["id"], 0, f"{RC} {n} [{u['h']}]", v, v, note)
    text = Path("RELEASE_NOTES.md").read_text(encoding="utf-8")
    secs = R.sections(text); at, h3, nc = {}, {}, {}
    tag = head = ""
    for i, l in enumerate(text.splitlines(), 1):
        if l.startswith("## "): tag, head = l[3:].strip(), ""
        elif l.startswith("### "): head = l[4:]
        at[i], h3[i] = tag, head
    surv = {r["tag"]: r for r in R.survey()}
    with ThreadPoolExecutor(4) as ex: na = dict(ex.map(no_action, secs)); un = {x[0]: x for x in ex.map(H.unchanged, secs) if x}
    M = H.merges()
    prod = collections.defaultdict(list); bullet = {}
    for t, _, body in secs:
        h = ""
        for i, l in body:
            if l.startswith("### "): h = l
            if not l.startswith("- "): continue
            ns = [int(x) for x in re.findall(r"#(\d{4,})", re.split(r"[A-Za-z(`*]", l[2:].replace(" and ", ", "), maxsplit=1)[0])]
            info = []
            for n in ns:
                sha, title = M.get(n, ("", ""))
                f = R.git("diff", "--name-only", sha + "^1", sha).stdout.split() if sha else []
                w = set(re.findall(r"[a-z]{4,}", l.lower())) - {"part", "main", "that", "with", "from"}
                info.append((n, bool(sha) and n not in surv[t]["foreign"], sum(x[:5] in (title + " " + " ".join(f)).lower() for x in w)))
                if any(x.startswith("custom_components/") for x in f) and re.match(r"### (Evidence|Tool|CI)", h): prod[t].append(n)
            bullet[i] = info
    for uid, line, _, s in T.units_of("RELEASE_NOTES.md", text, "D6"):
        s = " ".join(s.split()); h = uid.split("#")[1]; t = at.get(line, "")
        if h in got.get("8", {}) and h != "435ad70c50":
            v, note = got["8"][h]; v = "unverifiable" if v == "error" else v
            add(uid, line, f"{RC} 8 [{h}]", v, v, note); continue
        r = surv.get(t, {})
        if re.search(r"merges? since v", s):
            ok = r["stated"] in (r["merged"], r.get("own"))
            add(uid, line, f"rn_checks.py [{t}]", f"stated {r['stated']} merged {r['merged']}", "true" if ok else "false", f"{r['merged']} pull requests merged {r['prev']}..{t}")
        elif s.startswith("No action is needed"):
            k, a, b = na[t]
            add(uid, line, f"ledger.py no_action({t})", f"removed option keys {len(k)}, minimum Home Assistant {a} -> {b}", "true" if not k and a == b else "unverifiable", "an option key or the minimum version moved")
        elif s.startswith("Option keys and"):
            _, k, st = un[t]; leaf = [x for x in st if x != "options/advanced"]
            add(uid, line, f"rn_history.py [{t}]", f"removed keys {len(k)}, removed leaf steps {len(leaf)}", "true" if not k and not leaf else "false", f"removed: {k + leaf}")
        elif s.startswith("No change to the integration's behaviour"):
            p = prod[t]; add(uid, line, f"rn_history.py [{t}]", f"listed pull requests changing production files: {len(p)}", "unverifiable" if p else "true", f"{p} change production code; equal behaviour was not driven")
        elif s.startswith("- ") and bullet.get(next((i for i, l in enumerate(text.splitlines(), 1) if i >= line and s[:60] in " ".join(l.split())), 0)):
            i = next(i for i, l in enumerate(text.splitlines(), 1) if i >= line and s[:60] in " ".join(l.split())); b = bullet[i]
            foreign = [n for n, ok, _ in b if not ok]; weak = [n for n, _, w in b if w < 2]
            add(uid, line, f"rn_history.py [{t} {[n for n, _, _ in b]}]", f"merged in range {len(b) - len(foreign)}/{len(b)}; bullet words found in the merge title and paths {min(w for _, _, w in b)}",
                "false" if foreign else "unverifiable" if weak else "true", f"#{foreign} merged after {t}" if foreign else "merge title and paths do not state it")
        elif re.match(r"- Delivery record", s):
            n = int(re.search(r"#(\d+)", s)[1]); add(uid, line, f"rn_checks.py [{t}]", f"#{n} merged in range", "true" if n in M and n not in r["foreign"] else "false", "not in range")
        elif not re.search(r"[A-Za-z]{3}", s) or s.startswith("#") or re.fullmatch(r"v[\d.]+", s) or s.startswith("- None beyond"):
            add(uid, line, "", "", "no-claim", "")
        else:
            add(uid, line, "none", "not driven", "unverifiable", "a tooling sentence whose behaviour no offline production check decides")
    (HERE / "LEDGER.tsv").write_text("\t".join(T.HEADER) + "\n" + "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
    for f in (U.SV, "RELEASE_NOTES.md"):
        c = collections.Counter(r[5] for r in rows if r[0].startswith(f + "#"))
        print(f, dict(c)); print(f"RESULT {Path(f).name}_false={c['false']} units")
    print("RESULT load1=%.2f" % __import__("os").getloadavg()[0])

if __name__ == "__main__":
    main()
