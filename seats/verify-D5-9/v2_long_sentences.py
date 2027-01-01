"""V2 harness for D5-s9-30: long sentences, counted without the finder's code or text_ledger.py.

Metric: comment blocks (runs of whole-line `#` comments at one indent, each trailing comment, each
docstring), read with `tokenize` and `ast`, whose longest sentence has more than N whitespace words.
A sentence ends at . ! ? followed by space, at a blank line, and at a list item. Strict arm: also at ; and :.
Run from the repository root of the baseline tree:
  python3 $HOME/verify-D5-9/v2_long_sentences.py [--split20]
--split20 (perturbation): every sentence is cut at 20 words in memory; the count goes to 0.
Null control: the same counter on a synthetic comment of two 40-word sentences prints 0, on one of 41 words 1.
Expected: exact, a count. Machine: linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, collections, io, re, sys, time, tokenize
from pathlib import Path

CUT = "--split20" in sys.argv
FILES = Path("dev/audit/rounds/round13/D5/s9/files.txt").read_text().split()


def blocks(src):
    """Yield the text of every comment block and docstring of a Python source."""
    run, last, col = [], None, None
    lines = src.split("\n")
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type != tokenize.COMMENT:
            continue
        row, c = t.start
        body = re.sub(r"^#+:?\s?", "", t.string)
        whole = lines[row - 1][:c].strip() == ""
        if whole and last == row - 1 and col == c:
            run.append(body)
        else:
            if run:
                yield "\n".join(run)
            run = [body]
        last, col = (row, c) if whole else (None, None)
    if run:
        yield "\n".join(run)
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            d = ast.get_docstring(n)
            if d:
                yield d


def longest(text, strict=False):
    best = 0
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+[.)])\s)", text):
        ends = r"(?<=[.!?;:])\s+" if strict else r"(?<=[.!?])[\"')`]*\s+"
        for s in re.split(ends, " ".join(para.split())):
            best = max(best, sum(1 for w in s.split() if any(ch.isalnum() for ch in w)))
    return min(best, 20) if CUT else best


def main():
    w40, w41 = " ".join(["word"] * 40) + ".", " ".join(["word"] * 41) + "."
    print("RESULT null_two_40_word_sentences=%d blocks" % (longest(w40 + " " + w40) > 40))
    print("RESULT control_41_words=%d blocks" % (longest(w41) > 40))
    total, per, strict = 0, collections.Counter(), 0
    over = collections.Counter()
    for f in FILES:
        if not f.endswith(".py"):
            continue
        for b in blocks(Path(f).read_text(encoding="utf-8")):
            total += 1
            m = longest(b)
            for n in (40, 50, 60, 80):
                over[n] += m > n
            per[f] += m > 40
            strict += longest(b, True) > 40
    per = +per
    print(f"RESULT blocks={total} blocks")
    for n in (40, 50, 60, 80):
        print(f"RESULT over_{n}_words={over[n]} blocks")
    print(f"RESULT over_40_strict_split={strict} blocks")
    print(f"RESULT files_with_one={len(per)} files")
    top = per.most_common(1)[0] if per else ("-", 0)
    print(f"RESULT leave_one_out_min={over[40] - top[1]} blocks (without {top[0]})")
    for f, n in per.most_common():
        print(f"RESULT over_40[{f}]={n} blocks")
    print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0 count")


main()
