"""D14 detector, class N-comment-style.

Property: no comment block or docstring carries a sentence over 40
whitespace-separated words (D5 criterion C5), measured the way
tests/comment_ratchet.py and the D5 finders measure it.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-comment-style/detect.py --repo .
          [--lib <tree>]  where text_ledger/comment_ratchet are imported from
          (default: --repo; a synthetic fixture passes the real tree as --lib)
Count key: the comment/docstring UNIT yielded by
          tools/audit/text_ledger.py:units_of(path, text, "D5") (kind != file),
          split with tests/comment_ratchet.py:_split_trailing + paragraphs and
          text_ledger.sentences; a unit is an instance when any sentence of it
          has > 40 words. Not keyed on file names or on the ratchet's stored base.
Seam:     every such unit in custom_components/heatpump_optimizer/ (top-level
          .py and www/*.js), tests/ (.py/.mjs/.sh), tools/ (.py/.mjs/.sh) and
          .claude/workflows/ (.py/.js/.mjs/.sh).
Output:   `SEAM <file>:<line> guarded|instance`, per-area RESULT lines, then
          `RESULT seams=<N> instances=<M>`.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import sys

MAX_WORDS = 40
AREAS = {
    "production": ("custom_components/heatpump_optimizer", (".py", ".js")),
    "tests": ("tests", (".py", ".mjs", ".sh")),
    "tools": ("tools", (".py", ".mjs", ".sh")),
    "workflows": (".claude/workflows", (".py", ".js", ".mjs", ".sh")),
}
SKIP = {".git", "__pycache__", "node_modules", "hastub", "fixtures"}


def files(repo, top, suffixes):
    base = os.path.join(repo, top)
    for dp, dns, fns in os.walk(base):
        dns[:] = sorted(d for d in dns if d not in SKIP)
        for fn in sorted(fns):
            if fn.endswith(suffixes):
                yield os.path.relpath(os.path.join(dp, fn), repo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--lib", default=None)
    a = ap.parse_args()
    lib = os.path.abspath(a.lib or a.repo)
    sys.path.insert(0, os.path.join(lib, "tools", "audit"))
    sys.path.insert(0, os.path.join(lib, "tests"))
    import text_ledger  # noqa: E402
    import comment_ratchet as cr  # noqa: E402

    seams = instances = 0
    for area, (top, suf) in AREAS.items():
        a_seams = a_inst = 0
        for rel in files(a.repo, top, suf):
            with open(os.path.join(a.repo, rel), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            src = text.splitlines()
            try:
                units = list(text_ledger.units_of(rel, text, "D5"))
            except Exception as exc:  # unparsable file: report, do not count
                print(f"UNREAD {rel} {type(exc).__name__}")
                continue
            for _uid, line, kind, body in units:
                if kind == "file":
                    continue
                long_ = None
                for piece in cr._split_trailing(rel, src, line, kind, body):
                    for para in cr.paragraphs(kind, piece):
                        long_ = next((s for s in text_ledger.sentences(para)
                                      if len(s.split()) > MAX_WORDS), None)
                        if long_:
                            break
                    if long_:
                        break
                a_seams += 1
                if long_:
                    a_inst += 1
                    print(f"SEAM {rel}:{line} instance words={len(long_.split())}")
                else:
                    print(f"SEAM {rel}:{line} guarded")
        print(f"RESULT area_{area}_seams={a_seams} area_{area}_instances={a_inst}")
        seams += a_seams
        instances += a_inst
    print(f"RESULT seams={seams} instances={instances}")


if __name__ == "__main__":
    sys.exit(main())
