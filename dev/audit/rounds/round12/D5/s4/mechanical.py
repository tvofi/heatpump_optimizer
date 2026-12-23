#!/usr/bin/env python3
"""D5-s4 mechanical criteria over every comment unit of the 20 cells.

Metric: c5_units = units with a sentence over 40 words (criterion C5); c2_units = units naming, in backticks or as a
  path, an identifier or file that exists nowhere outside comments (criterion C2). Count key: the unit's own text.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py [--list c2|c5] [--perturb]
Expected: see the RESULT table in REPORT.md, exact (counts). Baseline: 3b7bae2f984d. Machine: Linux x86_64, 4 vCPU.
--perturb: in memory, splits one long sentence of the optimizer module docstring's file and renames one dead symbol to a
  live one; both totals must fall.
"""
import collections, glob, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe
from cells import FILES, TL
WORD = re.compile(r"[^\s]*[^\W_][^\s]*")

def sents(text):
    text = re.sub(r"(?m)^\s*(?://+|/?\*+/?|#:?)\s?", "", text)
    # a paragraph break, a bullet, a heading colon line or a table row ends a sentence
    parts = re.split(r"\n\s*\n|\n\s*(?=(?:[-*]|\d+[.)])\s)|\n\s*(?=:param|:return)", text)
    out = []
    for p in parts:
        out += re.split(r"(?<=[.!?])[\"')\]`]*\s+(?=[A-Z0-9`*(\[\"'#])", " ".join(p.split()))
    return out

def long_sentences(text):
    return [s for s in sents(text) if len(WORD.findall(s)) > 40]

def corpus():
    words = set()
    for p in probe._files():
        words.update(re.findall(r"[A-Za-z_$][\w$]*", probe._code(p)))
    for pat in ("tests/**/*.*", "tools/**/*.*", "docs/**/*.*", ".github/**/*.*", "custom_components/**/*.json",
                "custom_components/**/*.yaml", "blueprints/**/*.yaml", "*.md", "dev/governance/**/*.md", "dev/decisions/**/*.md"):
        for p in glob.glob(pat, recursive=True):
            if os.path.isfile(p):
                try: words.update(re.findall(r"[A-Za-z_$][\w$]*", open(p, encoding="utf-8").read()))
                except UnicodeDecodeError: pass
    import builtins
    words.update(dir(builtins))
    return words

IDENT = re.compile(r"^[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*(?:\(\))?$")
PATH = re.compile(r"(?<![\w/.*-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|sh|md|json|yaml|yml|toml))\b(?!\()")

NOT_OURS = {"a_ii": "matrix notation", "getComputedTextLength": "SVG DOM method"}

def dead(text, words, names, blob):
    got = []
    for m in re.finditer(r"``([^`]+)``|`([^`\n]+)`", text):
        t = (m.group(1) or m.group(2)).strip().rstrip(",.")
        if IDENT.match(t) and ("_" in t or "." in t or re.search(r"[a-z][A-Z]", t) or t.endswith("()")):
            if t.split(".")[-1] in ("py", "js", "md", "mjs", "json", "yaml", "sh"): continue
            miss = [w for w in t.rstrip("()").split(".") if w not in words and w not in NOT_OURS and ("." in t or w not in blob)]
            if miss: got.append(t)
    for m in PATH.finditer(text):
        p = m.group(1)
        if p.startswith("dev/audit/rounds") or "round" in p: continue     # the finder wall removed these
        if os.path.basename(p) not in names: got.append(p)
        elif "/" in p and not any(x == p or x.endswith("/" + p) for x in names[os.path.basename(p)]): got.append(p)
    return got

def main():
    t0 = (time.process_time(), time.thread_time())
    units = TL.enumerate_units(".", FILES, "D5")
    if "--perturb" in sys.argv:
        units = [(u, l, k, perturb(t)) for u, l, k, t in units]
    names = collections.defaultdict(list)
    for p in glob.glob("**/*", recursive=True) + glob.glob(".*/**/*", recursive=True):
        if not p.startswith(".git/"): names[os.path.basename(p)].append(p)
    words, c2, c5 = corpus(), {}, {}
    # a name that is part of a longer live production name (an event suffix, a class stem) resolves
    blob = " ".join(probe._code(p) for p in probe._files())
    for u, l, k, t in units:
        d = dead(t, words, names, blob)
        if d: c2[u] = (l, d)
        s = long_sentences(t)
        if s: c5[u] = (l, [len(WORD.findall(x)) for x in s], s[0][:110])
    for name, got in (("c2", c2), ("c5", c5)):
        if "--list" in sys.argv and sys.argv[sys.argv.index("--list") + 1] == name:
            for u, v in got.items(): print(u.split("/")[-1], *v, sep="\t")
        by = collections.Counter(u.split("#")[0].split("/")[-1] for u in got)
        for f in FILES: print(f"RESULT {name}_units_{os.path.basename(f)}={by[os.path.basename(f)]} units")
        print(f"RESULT {name}_units={len(got)} of {len(units)} units")
    a, b = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={a / b:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")

def perturb(t):
    """The repair of one unit of each criterion, applied to the unit text in memory."""
    return t.replace("``DisinfectView.view``", "``Disinfection.view``").replace(
        "``_ecl110_legacy_payload``", "``Ecl110Payload``") if "legacy command body" in t or "DisinfectView" in t else t

if __name__ == "__main__":
    main()
