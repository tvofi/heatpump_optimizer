#!/usr/bin/env python3
"""Enumerate every file in the job/hook/workflow-script surface that reads text a seat did not write.

Command: python3 dev/audit/rounds/round12/D11/s2/untrusted_sites.py [--lines]
Surface: .github/workflows/*.yml, tools/ci/**, .claude/hooks/**, .claude/workflows/*.js, plus every
in-tree script a workflow `run:` line invokes live (python3/node/bash <path>, not a --self-test call).
Untrusted sources matched: GitHub event payload text (body/title/comment/review/head_ref/
commit message, GITHUB_EVENT_PATH), REST reads of comments/reviews/issue or PR bodies,
and git commit-message reads (%s/%B/%b/log --format) of commits a seat may not have written.
Prints one `file` (or `file:line:source` with --lines) per site; RESULT files=<n> sites=<m>.
Count key: a file is in the universe iff one of its lines matches a SOURCE regex.
"""
import re, subprocess, sys
SOURCES = {
    "event_text": r"github\.event\.(pull_request|issue|comment|review|head_commit|commits)|github\.head_ref|GITHUB_EVENT_PATH|event\.json|context\.payload",
    "api_comments": r"/comments\b|issues/[^ \"']*/comments|/reviews\b|pulls/\{?[A-Za-z_$]*\}?/reviews",
    "api_body": r"\[[\"']body[\"']\]|\.body\b|get\([\"']body[\"']|\[[\"']title[\"']\]|\.title\b|--json body|--json title|jq [^|]*\.body",
    "git_message": r"--format=%[sBb]|--format=[\"']?%[sBb]|--pretty=%[sBb]|%\(contents|log -1 --format|\.message\b",
}
files = subprocess.run(["git", "ls-files", ".github/workflows", "tools/ci", ".claude/hooks", ".claude/workflows"],
                       capture_output=True, text=True, check=True).stdout.split()
files = [f for f in files if f.endswith((".yml", ".yaml", ".py", ".sh", ".js", ".mjs")) and
         (not f.startswith(".claude/workflows/") or f.endswith(".js"))]
INV = re.compile(r"(?:python3?(?: -I)?|node|bash) +\"?((?:tools|tests|\.claude|dev)/[A-Za-z0-9_./-]+\.(?:py|sh|mjs|js))")
for wf in [f for f in files if f.startswith(".github/workflows/")]:
    for l in open(wf, errors="replace").read().splitlines():
        if l.lstrip().startswith("#") or "self-test" in l or "selftest" in l:
            continue
        for m in INV.finditer(l):
            if m.group(1) not in files:
                try:
                    open(m.group(1)).close(); files.append(m.group(1))
                except OSError:
                    pass
hits = {}
for f in files:
    try:
        lines = open(f, errors="replace").read().splitlines()
    except OSError:
        continue
    for i, l in enumerate(lines, 1):
        for k, rx in SOURCES.items():
            if re.search(rx, l):
                hits.setdefault(f, []).append((i, k))
                break
if "--lines" in sys.argv:
    for f, hs in sorted(hits.items()):
        for i, k in hs:
            print(f"{f}:{i}:{k}")
else:
    for f in sorted(hits):
        print(f)
print(f"RESULT files={len(hits)} files")
print(f"RESULT sites={sum(len(v) for v in hits.values())} lines")
print(f"RESULT surface={len(files)} files")
