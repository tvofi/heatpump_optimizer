"""Sentences over 40 words in comment units. Usage: python3 longsent.py ROOT [file:line:kind ...]
A comment unit is the run of '#' lines starting at <line>; a docstring unit is the
docstring whose opening quote is at <line>. A dashed section-title line is not a sentence."""
import ast, re, sys, pathlib
ROOT = pathlib.Path(sys.argv[1])
ANCHORS = sys.argv[2:]
def unit_text(f, line, kind):
    src = (ROOT / f).read_text()
    L = src.split("\n")
    if kind == "docstring":
        for n in ast.walk(ast.parse(src)):
            body = getattr(n, "body", None)
            if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str) and body[0].lineno == line:
                return body[0].value.value
        return ""
    out, i = [], line - 1
    while i < len(L) and L[i].strip().startswith("#"):
        out.append(re.sub(r"^\s*#:?\s?", "", L[i])); i += 1
    return "\n".join(out)
def sentences(t):
    keep = []
    for ln in t.split("\n"):
        if re.match(r"^\s*-{2,}.*-{2,}\s*$", ln) or re.match(r"^\s*[-=]{5,}\s*$", ln):
            continue  # a dashed section title, not a sentence
        keep.append(ln)
    t = " ".join(keep)
    t = re.sub(r"\b(e\.g|i\.e|etc|vs|cf)\.", lambda m: m.group(0).replace(".", "\0"), t)
    t = re.sub(r"(\d)\.(\d)", "\\1\0\\2", t)
    return [p.replace("\0", ".") for p in re.split(r"(?<=[.!?])\s+(?=\S)", t) if p.strip()]
hits = 0
for a in ANCHORS:
    f, line, kind = a.rsplit(":", 2)
    long = [len(s.split()) for s in sentences(unit_text(f, int(line), kind)) if len(s.split()) > 40]
    if long:
        hits += 1
        print(f"{f}:{line} sentences over 40 words: {long}")
print(f"RESULT units_with_sentence_over_40_words={hits}")
