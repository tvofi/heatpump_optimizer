#!/usr/bin/env python3
"""Folds the per-row evidence tables into LEDGER.tsv and re-reads every cited line.

Metric: rows per verdict; an AGREE row stays true only where the cited line (within 12 lines) carries a token of the quote.
Hooks tools/audit/text_ledger.py:enumerate_units, the unit list the ledger must cover.
Run: REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/build_ledger.py <evidence dir> <units.txt>
"""
import glob, os, re, subprocess, sys
from functools import lru_cache
EV, UNITS = sys.argv[1:3]
REPO, HERE, PKG = os.environ.get("REPO", "."), os.path.dirname(os.path.abspath(__file__)), "custom_components/heatpump_optimizer/"
units = [l.rstrip("\n").split("\t") for l in open(UNITS)]
known = {u[0] for u in units}
ev = {}
second = lambda n: bool(re.match(r"(configb|readmeb|rnb)", os.path.basename(n)))
for f in sorted(glob.glob(EV + "/*.tsv"), key=second):
    for l in open(f):
        c = (l.rstrip("\n").split("\t") + [""] * 5)[:5]
        if c[0] in known and c[1] in ("NOCLAIM", "AGREE", "CONTRADICT", "UNDECIDED"):
            if not (second(f) and c[1] == "UNDECIDED" and ev.get(c[0], ["", "UNDECIDED"])[1] != "UNDECIDED"):
                ev[c[0]] = c
over = {}
for l in open(HERE + "/judged.tsv"):  # the finder's own verdicts: id, verdict, command, result, truth
    if l.strip() and not l.startswith("#"):
        c = (l.rstrip("\n").split("\t") + [""] * 5)[:5]
        over[c[0]] = c
merged = {}
if os.path.exists(HERE + "/merges.tsv"):
    for l in open(HERE + "/merges.tsv"):
        c = l.rstrip("\n").split("\t")
        if c[0] == "ROW":
            merged[int(c[2])] = c


@lru_cache(None)
def text(ref, path):
    if ref is None:
        try:
            return open(path).read().splitlines()
        except (OSError, UnicodeDecodeError):
            return None
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True, text=True)
    return r.stdout.splitlines() if r.returncode == 0 else None


def reread(cite, quote, unit):
    """(command, line text) of the first cited place that carries a token of the quote, or None."""
    toks = {t for t in re.findall(r"[A-Za-z_]{4,}|\d+(?:\.\d+)?", quote)}
    refs = re.findall(r"(v\d+\.\d+\.\d+)", cite) + [None]
    for path, n in re.findall(r"([\w./-]+\.(?:py|json|yaml|yml|js|mjs|md|txt|css|sh)):(\d+)", cite):
        for cand in dict.fromkeys((path, PKG + path, PKG + "translations/" + path, PKG + "www/" + path)):
            cand = cand.replace("/root/audit-r13-baseline/", "")
            for ref in refs:
                body = text(ref, cand)
                if body is None:
                    continue
                a = max(0, int(n) - 13)
                near = "\n".join(body[a:int(n) + 12])
                if not toks or any(t in near for t in toks):
                    shown = re.sub(r"\s+", " ", body[int(n) - 1])[:120] if int(n) <= len(body) else ""
                    cmd = f"sed -n {n}p {cand}" if ref is None else f"git show {ref}:{cand} | sed -n {n}p"
                    return cmd, shown or quote[:120]
    return None


clean = lambda s: re.sub(r"\s+", " ", s).strip() or "-"
out, stat = [], {}
for uid, line, _kind, sentence in units:
    e = ev.get(uid, [uid, "UNDECIDED", "", "", "no evidence row"])
    kind, cmd, res, verdict, truth = "claim", "", "", "", ""
    if uid in over:
        _, verdict, cmd, res, truth = over[uid]
    elif e[1] == "NOCLAIM":
        kind, verdict = "no-claim", "-"
    elif e[1] == "AGREE":
        hit = reread(e[2], e[3], uid)
        if hit:
            (cmd, res), verdict = hit, "true"
        else:
            cmd, res, verdict, truth = f"re-read of {e[2] or 'no citation'}", "the citation does not carry the quoted value", "unverifiable", f"not confirmed on re-read: {e[3]} {e[4]}"
    else:
        cmd, res, verdict = f"search: {e[2] or '-'}", e[3] or "no deciding code found", "unverifiable"
        truth = f"not decided: {e[4] or e[3]}"
        m = merged.get(int(line)) if uid.startswith("RELEASE_NOTES") else None
        if m and m[4] == "merged" and m[5]:
            words = lambda s: {w for w in re.findall(r"[a-z]{4,}", s.lower())}
            common = words(sentence) & words(m[5])
            if len(common) >= 3:
                cmd, res, verdict, truth = f"git log --first-parent {m[1]} range", f"#{m[3]} merged there as: {m[5]}", "true", ""
    if kind == "no-claim":
        cmd = res = truth = ""
    out.append("\t".join([uid, line, kind, clean(cmd) if kind == "claim" else "", clean(res) if kind == "claim" else "", verdict, clean(truth) if truth else ""]))
    k = (uid.split("#")[0], verdict)
    stat[k] = stat.get(k, 0) + 1
open(HERE + "/LEDGER.tsv", "w").write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n" + "\n".join(out) + "\n")
for (f, v), n in sorted(stat.items()):
    print(f, v, n, sep="\t")
print(f"RESULT ledger_rows={len(out)} count")
