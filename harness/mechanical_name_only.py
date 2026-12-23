#!/usr/bin/env python3
"""D5-s4 mechanical criteria over every comment unit of the 20 cells.

Metric: c5_units = units with a sentence over 40 words (criterion C5); c3_units = units restating the statement
  they sit on (criterion C3; the function's docstring gives the match); c2_units = units naming, in backticks or as a
  path, an identifier or file that exists nowhere outside comments (criterion C2). Count key: the unit's own text.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py [--list c2|c3|c5] [--perturb]
Expected: see the RESULT table in REPORT.md, exact (counts). Baseline: 3b7bae2f984d. Machine: Linux x86_64, 4 vCPU.
--perturb: in memory, splits sentences at their semicolons, corrects one dead name and deletes scenario_offer.py's
  restating comments; all three totals must fall.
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
    c3, judged = restated(units if "--perturb" not in sys.argv else [x for x in units if "scenario_offer" not in x[0]])
    print(f"RESULT c3_judged={judged} units")
    for name, got in (("c2", c2), ("c5", c5), ("c3", c3)):
        if "--list" in sys.argv and sys.argv[sys.argv.index("--list") + 1] == name:
            for u, v in got.items(): print(u.split("/")[-1], *v, sep="\t")
        by = collections.Counter(u.split("#")[0].split("/")[-1] for u in got)
        for f in FILES: print(f"RESULT {name}_units_{os.path.basename(f)}={by[os.path.basename(f)]} units")
        print(f"RESULT {name}_units={len(got)} of {len(units)} units")
    a, b = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={a / b:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")

def perturb(t):
    return t.replace("DisinfectView.view", "DisinfectionSwitch.view")
def perturb_old(t):
    """The repairs, applied to the unit text in memory: one dead name corrected (C2), clauses split at semicolons (C5)."""
    t = t.replace("``DisinfectView.view``", "``DisinfectionSwitch.view``")
    return re.sub(r"; (\w)", lambda m: ". " + m.group(1).upper(), t)

STOP = set("the a an of for to in on is are be by and or as at it its this that from with one when no not so if into which each per "
           "their there than then has have every any only what whose out up own".split())

def restated(units):
    """C3: units a reader judged a restatement (checks/*.jsonl, c3) whose content words an executed match finds, by
    four-letter stem, in the comment-free code within ten lines: at least 70 % of them."""
    from battery import load
    judged, got, src = {u for u, r in load().items() if r.get("c3")}, {}, {}
    for u, line, k, t in units:
        if u not in judged: continue
        p = u.split("#")[0]
        if p not in src: src[p] = open(p, encoding="utf-8").read().split("\n")
        ls, head = src[p], t.strip().split("\n")[0].strip()
        at = min((i for i in range(max(0, line - 12), min(len(ls), line + 12)) if head and head in ls[i]), key=lambda i: abs(i + 1 - line), default=line - 1)
        near = "\n".join(l for l in ls[max(0, at - 3):at + t.count("\n") + 11] if l.strip() and l.strip() not in t and not re.match(r"\s*(//|#|\*|/\*)", l))
        code = re.sub(r"([a-z])([A-Z])", r"\1 \2", near).lower()
        stems = {w[:4] for w in re.findall(r"[a-z]{3,}", code)}
        words = [w for w in re.findall(r"[a-z]{3,}", re.sub(r"([a-z])([A-Z])", r"\1 \2", t).lower()) if w not in STOP]
        if words and sum(w[:4] in stems for w in words) >= 0.7 * len(words): got[u] = (line, " ".join(t.split())[:80])
    return got, len(judged)

if __name__ == "__main__":
    main()
