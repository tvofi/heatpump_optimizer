#!/usr/bin/env python3
"""D14 detector, class N-copy-style (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-copy-style/detect.py --repo .

Property: inside one user-facing text surface (one language), every string
keeps the surface's own style rule; a string that breaks the rule its siblings
keep is an instance. Rules checked, each a seam per surface:
  quote     quoted spans use one quoting form per surface: straight double
            "x", straight single 'x', or typographic (“x” „x“ ”x” «x» ‘x’ ‚x‘).
            Instance: more than one form present (the minority form is the break).
  degree    temperatures carry the degree sign: instance when the surface has
            both `°C` and a bare `<number> C`.
  titlecase config/options page titles (sentence-case languages en sv da nb fi):
            instance when some, but fewer than half, of the titles are Title
            Case (>= 2 later words of >= 4 letters, all capitalised, not
            all-caps acronyms).
Excluded from `quote`: a quoted single identifier/placeholder/strftime
token (a code literal) and an HTML attribute value (span right after `=`).
The product name is stripped before the title-case test. YAML surfaces read
only `name`/`description` values.
Surfaces: custom_components/**/translations/<lang>.json, strings.json, the
card's STRINGS table per language (evaluated in a Node vm from the card
source), services.yaml, and blueprints/**/*.yaml (one surface, English).
Count's key: the delivered string VALUES (JSON/YAML keys excluded), so a copy
fix that rewrites the string moves the count. SEAM = (surface, rule) where the
rule applies (the surface has a quoted span / a temperature / titles);
INSTANCE = a seam whose rule is broken. Static: RESULT thread_factor printed 1.0.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

QUOTE_FORMS = {
    "double": re.compile(r'"[^"\n]{1,80}"'),
    "single": re.compile(r"(?<![\w])'[^'\n]{1,80}'(?![\w])"),
    "typographic": re.compile(r"“[^”\n]{1,80}”|„[^“”\n]{1,80}[“”]|”[^”“\n]{1,80}”|«[^»\n]{1,80}»|‘[^’\n]{1,80}’|‚[^‘\n]{1,80}‘"),
}
# A quoted single token that is an identifier or a placeholder ('dhw_entity',
# 'hours', "{q}") or a strftime pattern is a code literal, not prose quoting;
# a span opened right after `=` is an HTML attribute value. Both are skipped.
CODE_LITERAL = re.compile(r"^(?:[a-z][a-z0-9_]*|\{\w+\}|%[%\w:]*)$")
PRODUCT_NAMES = ("Heat Pump Optimizer",)


def quote_spans(form, text):
    out = []
    for m in QUOTE_FORMS[form].finditer(text):
        inner = m.group(0)[1:-1]
        if form != "typographic" and (CODE_LITERAL.match(inner) or text[max(0, m.start() - 1):m.start()] == "="):
            continue
        out.append(m.group(0))
    return out


DEG_BARE = re.compile(r"\b\d+(?:[.,]\d+)? C\b")
SENTENCE_CASE_LANGS = {"en", "sv", "da", "nb", "fi"}


def leaves(d):
    if isinstance(d, dict):
        for v in d.values():
            yield from leaves(v)
    elif isinstance(d, list):
        for v in d:
            yield from leaves(v)
    elif isinstance(d, str):
        yield d


def titles(d):
    out = []
    for sec in ("config", "options"):
        for step in (d.get(sec, {}) or {}).get("step", {}).values():
            if isinstance(step, dict) and isinstance(step.get("title"), str):
                out.append(step["title"])
    return out


def is_title_case(t):
    for name in PRODUCT_NAMES:
        t = t.replace(name, "")
    words = re.findall(r"[^\W\d_][\w'-]*", t)[1:]
    long = [w for w in words if len(w) >= 4 and not w.isupper()]
    return len(long) >= 2 and all(w[0].isupper() for w in long)


def user_leaves(d, keys=("name", "description")):
    """String values under user-facing keys only (templates and ids excluded)."""
    if isinstance(d, dict):
        for k, v in d.items():
            if k in keys and isinstance(v, str):
                yield v
            else:
                yield from user_leaves(v, keys)
    elif isinstance(d, list):
        for v in d:
            yield from user_leaves(v, keys)


def yaml_strings(path):
    try:
        import yaml
    except ImportError:
        return None

    class L(yaml.SafeLoader):
        pass
    L.add_multi_constructor("!", lambda loader, suffix, node: None)
    return list(user_leaves(yaml.load(open(path, encoding="utf-8"), Loader=L)))


CARD_JS = r"""
const fs=require("fs"),vm=require("vm");const src=fs.readFileSync(process.argv[1],"utf8");
const i=src.indexOf("const STRINGS = {"),j=src.indexOf("\n};\n",i);
process.stdout.write(JSON.stringify(vm.runInNewContext("("+src.slice(i+16,j+2)+")")));"""


def surfaces(repo):
    comp = os.path.join(repo, "custom_components")
    for p in sorted(glob.glob(os.path.join(comp, "*", "translations", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        lang = os.path.splitext(os.path.basename(p))[0]
        yield os.path.relpath(p, repo), lang, list(leaves(d)), titles(d)
    for p in sorted(glob.glob(os.path.join(comp, "*", "strings.json"))):
        d = json.load(open(p, encoding="utf-8"))
        yield os.path.relpath(p, repo), "en", list(leaves(d)), titles(d)
    for p in sorted(glob.glob(os.path.join(comp, "*", "www", "*.js"))):
        if "const STRINGS = {" not in open(p, encoding="utf-8").read():
            continue
        try:
            table = json.loads(subprocess.check_output(["node", "-e", CARD_JS, p], text=True))
        except (OSError, subprocess.CalledProcessError) as e:
            print(f"GAP card STRINGS unreadable ({e})", file=sys.stderr)
            continue
        for lang, d in sorted(table.items()):
            yield f"{os.path.relpath(p, repo)}::STRINGS.{lang}", lang, list(leaves(d)), []
    for p in sorted(glob.glob(os.path.join(comp, "*", "services.yaml"))):
        s = yaml_strings(p)
        if s is not None:
            yield os.path.relpath(p, repo), "en", s, []
    bp = []
    for p in sorted(glob.glob(os.path.join(repo, "blueprints", "**", "*.yaml"), recursive=True)):
        s = yaml_strings(p)
        bp.extend(s or [])
    if bp:
        yield "blueprints/**/*.yaml", "en", bp, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    seams = inst = 0
    for name, lang, strings, tlist in surfaces(args.repo):
        text = "\n".join(strings)
        counts = {k: len(quote_spans(k, text)) for k in QUOTE_FORMS}
        if any(counts.values()):
            seams += 1
            forms = [k for k, v in counts.items() if v]
            bad = len(forms) > 1
            inst += bad
            detail = " ".join(f"{k}={v}" for k, v in counts.items())
            print(f"SEAM {name} quote {'instance' if bad else 'guarded'} {detail}")
        bare, sign = len(DEG_BARE.findall(text)), text.count("°C")
        if bare or sign:
            seams += 1
            bad = bool(bare and sign)
            inst += bad
            print(f"SEAM {name} degree {'instance' if bad else 'guarded'} bare={bare} sign={sign}")
        if tlist and lang in SENTENCE_CASE_LANGS:
            seams += 1
            tc = [t for t in tlist if is_title_case(t)]
            bad = 0 < len(tc) < len(tlist) / 2
            inst += bad
            print(f"SEAM {name} titlecase {'instance' if bad else 'guarded'} title_case={len(tc)}/{len(tlist)}"
                  + (f" e.g. {tc[0]!r}" if tc else ""))
    print("RESULT thread_factor=1.0")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
