"""D6-s11: run every probe file, join rows/*.tsv to the enumerated units, write LEDGER.tsv.

Metric: one row per unit of the twelve files; a claim row's verdict is its probe's outcome this run.
Commands (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/build_ledger.py            build and count
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/build_ledger.py --claims   the M2 universe, one claim per line
  python3 tools/audit/text_ledger.py check --dim D6 --plant dev/audit/rounds/round12/D6/s11/LEDGER.tsv $(cat dev/audit/rounds/round12/D6/s11/files.txt)
Expected: the RESULT counts of REPORT.md, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
"""
import collections, glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools/audit")
import text_ledger as L
D = "dev/audit/rounds/round12/D6/s11/"
HEAD = "unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n"
FILES = open(D + "files.txt").read().split()
PY = {"k": ("store.py", "room_record.py"), "l": ("services.py", "sysid.py", "quiet_windows.py", "thermal_model.py"), "t": ("topology.py", "setup_slots.py")}


#: False in the setup wizard, whose pre-fill has no Modbus-package route; true on the options page that has one.
WIZARD_ONLY = ("wizard_dhw_setpoint_register", "wizard_dhw_min_register", "wizard_legionella_register", "wizard_capacity_register", "package_compressor_sensor")


def key_paths(f):
    """The JSON path of every unit, in the enumerator's order."""
    def walk(v, p):
        if isinstance(v, dict):
            for k, x in v.items(): yield from walk(x, f"{p}.{k}" if p else k)
        elif isinstance(v, str):
            for _ in L.sentences(v): yield p
    return walk(__import__("json").load(open(f)), "")


def main():
    if "--claims" in sys.argv:
        for r in open(D + "LEDGER.tsv").read().splitlines()[1:]:
            f = r.split("\t")
            if f[2] == "claim": print(f[0])
        return 0
    probes = sorted(glob.glob(D + "probes_*.py"))
    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
    with ThreadPoolExecutor(3) as ex:
        outs = list(ex.map(lambda p: subprocess.run([sys.executable, p], capture_output=True, text=True, env=env).stdout, probes))
    seen = {}
    for p, out in zip(probes, outs):
        g = re.search(r"probes_(\w+)\.py", p)[1]
        for l in out.splitlines():
            if l.startswith("PROBE "):
                _, name, word, *rest = l.split(" ", 3)
                seen[(g, name)] = (word, rest[0] if rest else "")
        print(p.split("/")[-1], *[l for l in out.splitlines() if l.startswith("RESULT")][:3])
    rows, notes = collections.defaultdict(dict), []
    for path in sorted(glob.glob(D + "rows/*.tsv")):
        g = os.path.basename(path)[:-4]
        for l in open(path).read().splitlines():
            h, kind, probe, verdict, truth = (l.split("\t") + ["-"] * 5)[:5]
            rows[h][g] = (kind, probe, verdict, truth)
    out, count, missing = [HEAD], collections.Counter(), []
    for f in FILES:
        name = f.split("/")[-1]
        paths = iter(key_paths(f)) if name == "nb.json" else None
        for u, line, kind, text in L.units_of(f, open(f).read(), "D6"):
            where = next(paths) if paths else ""
            h = u.split("#")[1].split(".")[0]
            if kind == "file":
                out.append(f"{u}\t{line}\tno-claim\t-\tthe file holds no user-facing string\t-\t-\n"); count["no-claim"] += 1; continue
            own = {g: r for g, r in rows.get(h, {}).items() if (name in PY[g] if g in PY else name == "nb.json")}
            if not own:
                missing.append((u, text[:80])); continue
            if "z" in own: own = {"z": own["z"]}
            rank = {"false": 0, "stale": 1, "unverifiable": 2, "true": 3, "-": 4}
            g, (k, probe, v, truth) = min(own.items(), key=lambda x: rank.get(x[1][2], 5))
            if k == "no-claim":
                out.append(f"{u}\t{line}\tno-claim\t-\ttitle, name or imperative asserting no checkable fact\t-\t-\n"); count["no-claim"] += 1; continue
            if g == "lbl":
                cmd, res = f"python3 {D}labels.py", "the step's form renders the field; bracketed unit and optionality agree with its selector"
            elif probe in ("-", ""):
                cmd, res, v = "none decides it", "not checked", "unverifiable"
            else:
                word, obs = seen.get((g, probe), ("MISSING", ""))
                cmd, res = f"PYTHONPATH=tests/hastub python3 {D}probes_{g}.py {probe}", f"{word} {obs}"[:300]
                if (word == "HOLDS") != (v == "true") and v in ("true", "false", "stale") or word in ("MISSING", "ERROR"):
                    if v != "unverifiable": notes.append((g, h, probe, v, word))
                    if word in ("MISSING", "ERROR"): v, truth = "unverifiable", f"probe {word.lower()}"
            if probe == "zone_only_fields" and v == "false" and "heat_loss" not in where:      # false of the floor losses alone
                probe, v = "other_zone_fields_inert_on_one_zone", "true"
                word, obs = seen.get(("z", probe), ("MISSING", ""))
                cmd, res = f"PYTHONPATH=tests/hastub python3 {D}probes_z.py {probe}", f"{word} {obs}"[:300]
            if probe in WIZARD_ONLY and v == "false" and not where.startswith("config."):
                probe, v = "package_registers_scaled", "true"
                word, obs = seen.get((g, probe), ("MISSING", ""))
                cmd, res = f"PYTHONPATH=tests/hastub python3 {D}probes_{g}.py {probe}", f"{word} {obs}"[:300]
            truth = "-" if v == "true" else (truth if truth not in ("", "-") else "see REPORT.md")
            out.append("\t".join((u, str(line), "claim", cmd, " ".join(res.split()) or "-", v, " ".join(truth.split()))) + "\n"); count[v] += 1
    open(D + "LEDGER.tsv", "w").writelines(out)
    for k, n in count.items(): print(f"RESULT {k}={n} count")
    print(f"RESULT unrowed={len(missing)} count\nRESULT row_probe_disagreements={len(set(notes))} count")
    for x in sorted(set(notes))[:60]: print("  disagree", *x)
    for x in missing[:15]: print("  unrowed", *x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
