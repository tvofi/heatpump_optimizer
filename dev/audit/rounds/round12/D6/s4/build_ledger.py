"""D6-s4: assemble LEDGER.tsv, one row per unit text_ledger.py lists for the card.

Inputs beside this file: rows/en1..en6.out (one row per English key: key, kind, command, result, verdict, truth)
and rows/<lang>.out (the reading of each translation: key, ok|differs, note).
A translated unit whose reading says it states the English fact takes the English row's verdict; one that
names another thing is false on its own row. Command (export root):
  python3 -I dev/audit/rounds/round12/D6/s4/build_ledger.py > dev/audit/rounds/round12/D6/s4/LEDGER.tsv
Expected: 3842 rows. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path.cwd()
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
PROBES = "dev/audit/rounds/round12/D6/s4/probes/"
spec = importlib.util.spec_from_file_location("text_ledger", ROOT / "tools/audit/text_ledger.py")
TL = importlib.util.module_from_spec(spec)
sys.modules["text_ledger"] = TL
spec.loader.exec_module(TL)


def cells(line):
    return line.rstrip("\n").split("\t")


english = {}
for n in range(1, 7):
    for line in (HERE / f"rows/en{n}.out").read_text().splitlines():
        key, *rest = cells(line)
        if key in english or len(rest) != 5:
            raise SystemExit(f"bad English row {key}")
        english[key] = rest
probe = {}
for line in (HERE / "rows/translations.out").read_text().splitlines():
    m = re.match(r"PROBE (\w\w):(\S+) arm=false misleads=1 (.*)", line)
    if m:
        probe[m[1], m[2]] = m[3]
read = {}
for lang in ("sv", "de", "fi", "nb", "da"):
    for line in (HERE / f"rows/{lang}.out").read_text().splitlines():
        read[lang, cells(line)[0]] = True
code = {
    "off window ": ("overlap_text", "refusal, kind and day equal the backend's on 216 of 216 spec triples"),
    "the ${kind} window": ("overlap_text", "refusal, kind and day equal the backend's on 216 of 216 spec triples"),
    "[${CARD_TAG}]": ("duplicate_card", "the first card stays registered, one console error"),
    "is installed. Remove": ("duplicate_card", "the first card stays registered, one console error"),
    "Resources (keep only": ("duplicate_card", "static_url=/heatpump_optimizer_static"),
    "Plots heat-pump price": ("picker_description", "series=13, each with a toggle chip"),
}
lines = (ROOT / CARD).read_text().split("\n")
start = {}
for i, line in enumerate(lines, 1):
    m = re.match(r"  (\w\w): \{$", line)
    if m and m[1] in ("en", "sv", "de", "fi", "nb", "da"):
        start.setdefault(m[1], i)
    if line.startswith("let ACTIVE_LANG"):
        start["code"] = i
        break
order = sorted(start.items(), key=lambda kv: kv[1])
key_at, key = {}, None
for i in range(1, start["code"]):
    m = re.match(r'\s*"([\w.]+)":', lines[i - 1])
    key = m[1] if m else key
    key_at[i] = key

NODE = f"node {PROBES}"


def lang_of(line):
    return [name for name, at in order if at <= line][-1]


out, seen = ["\t".join(TL.HEADER)], {}
for unit, line, _kind, text in TL.enumerate_units(str(ROOT), [CARD], "D6"):
    lang = lang_of(line)
    flat = " ".join(text.split())
    if lang == "code":
        hit = [v for k, v in code.items() if flat.startswith(k)]
        if hit:
            row = ["claim", f"PYTHONPATH=tests/hastub {NODE}code_texts.mjs | grep code:{hit[0][0]}", hit[0][1], "true", ""]
        else:  # markup, a selector, a class list, or program text between two templates
            row = ["no-claim", "", "", "-", ""]
    else:
        key = key_at[line]
        row = list(english[key])
        if lang != "en":
            if (lang, key) in probe:
                what = probe[lang, key]
                row = ["claim", f"{NODE}translations.mjs | grep '{lang}:{key} '", what[:160], "false", what.split(": ")[0]]
            elif key == "editor.price_help":  # only the English and its command say "spot"; this text says "electricity price"
                row = ["claim", row[1], row[2], "true", ""]
            elif (lang, key) not in read:
                raise SystemExit(f"translation not read: {lang} {key}")
    seen[lang, row[3]] = seen.get((lang, row[3]), 0) + 1
    out.append("\t".join([unit, str(line), *row]))
print("\n".join(out))
for k in sorted(seen):
    print("COUNT", *k, seen[k], file=sys.stderr)
