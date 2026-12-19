#!/usr/bin/env python3
"""D14 detector, class N-orphan-doc.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-orphan-doc/detect.py --repo .
Property: a reader document (docs/*.md, the D5 reader set beside README.md)
is linked from no other document of the reader set (README.md, docs/*.md,
docs/*.html), so no navigation path reaches it.
Count key: seams = docs/*.md; instances = seams with zero inbound links from
any other reader-set document, less a redirect stub (first heading "# Moved"),
which exists for old external links and is listed `not-applicable`.
docs/design/**.md are design records, outside the reader set (D5.md step 2).
A second line reports seams unreachable from README.md by following links
(informational, `unreachable=`). Baseline SHA 20d2f3a9e5; stdlib only.
"""
import argparse, os, re, posixpath
from pathlib import Path

MD_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF_DEF = re.compile(r"^\s*\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", re.M)
HTML_HREF = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def targets(path, text):
    if path.endswith(".md"):
        text = FENCE.sub("", text)
        raw = MD_LINK.findall(text) + REF_DEF.findall(text) + HTML_HREF.findall(text)
    else:
        raw = HTML_HREF.findall(text)
    out = set()
    base = posixpath.dirname(path)
    for t in raw:
        if re.match(r"^[a-z]+:", t, re.I) or t.startswith("#"):
            continue
        t = t.split("#", 1)[0].split("?", 1)[0]
        if not t:
            continue
        out.add(posixpath.normpath(posixpath.join(base, t)))
    return out


def reader_set(repo):
    docs = sorted(p.relative_to(repo).as_posix() for p in (repo / "docs").glob("*.md")) if (repo / "docs").is_dir() else []
    html = sorted(p.relative_to(repo).as_posix() for p in (repo / "docs").glob("*.html")) if (repo / "docs").is_dir() else []
    srcs = (["README.md"] if (repo / "README.md").is_file() else []) + docs + html
    return docs, srcs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    repo = Path(ap.parse_args().repo).resolve()
    docs, srcs = reader_set(repo)
    graph = {s: targets(s, (repo / s).read_text(encoding="utf-8", errors="replace")) for s in srcs}
    inbound = {d: sorted(s for s in srcs if s != d and d in graph[s]) for d in docs}
    seen, stack = set(), ["README.md"]
    while stack:
        s = stack.pop()
        if s in seen or s not in graph:
            continue
        seen.add(s)
        stack.extend(graph[s])
    inst = 0
    for d in docs:
        redirect = (repo / d).read_text(encoding="utf-8", errors="replace").lstrip().startswith("# Moved")
        st = "guarded" if inbound[d] else ("not-applicable(redirect)" if redirect else "instance")
        inst += st == "instance"
        print(f"{d}:1 {st} inbound={len(inbound[d])} reachable_from_readme={'yes' if d in seen else 'no'}")
    print(f"RESULT unreachable={sum(d not in seen for d in docs)}")
    print(f"RESULT seams={len(docs)} instances={inst}")


if __name__ == "__main__":
    main()
