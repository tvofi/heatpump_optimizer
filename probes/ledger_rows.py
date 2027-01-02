#!/usr/bin/env python3
"""Was every dropped row of the mutation ledger a row of a line that is gone?

  python3 ledger_rows.py BASE HEAD        in the repository

A row is anchored to a file and a function and holds the line it changes (`old`). Printed: each dropped row whose line still stands in that very
function at HEAD, and each row kept at HEAD whose line does not (only for the files the two commits differ in).
"""
import ast
import json
import subprocess
import sys

base, head = sys.argv[1:3]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def parts(text):
    """Each function of a module by its dotted name, as lines."""
    lines, out = text.splitlines(), {"<module>": text.splitlines()}

    def walk(node, name):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                full = f"{name}.{child.name}" if name else child.name
                out.setdefault(full, []).extend(lines[child.lineno - 1:child.end_lineno])
                walk(child, full)
            else:
                walk(child, name)
    walk(ast.parse(text), "")
    return out


SEEN = {}


def stands(anchor, old):
    path, rest = anchor.split(":", 1)
    where = rest.split(" ")[0]
    if path not in SEEN:
        got = subprocess.run(["git", "show", f"{head}:{path}"], capture_output=True, text=True)
        SEEN[path] = parts(got.stdout) if not got.returncode else None
    if SEEN[path] is None or where not in SEEN[path]:
        return False
    body = [x.strip() for x in SEEN[path][where]]
    want = [x.strip() for x in old.strip().splitlines()]
    return any(body[i:i + len(want)] == want for i in range(len(body)))


def rows(filt, at):
    for path in git("diff", "--no-renames", "--name-only", f"--diff-filter={filt}", base, head, "--", "tests/mutation_ledger").splitlines():
        yield path, json.loads(git("show", f"{at}:{path}"))


dropped = list(rows("D", base))
left = [(p, r["old"].strip()[:150]) for p, r in dropped if stands(r["anchor"], r["old"])]
print(f"RESULT dropped={len(dropped)} whose_line_still_stands={len(left)}")
for p, line in left:
    print("  ", p.split("mutation_ledger/")[1], "|", line)
changed = {x for x in git("diff", "--name-only", base, head, "--", "custom_components").splitlines()}
kept = [p for p in git("ls-tree", "-r", "--name-only", head, "tests/mutation_ledger").splitlines() if any(p.split("/")[3] == c.rsplit("/", 1)[1] for c in changed)]
stale = []
blob = subprocess.run(["git", "cat-file", "--batch"], input="".join(f"{head}:{p}\n" for p in kept), capture_output=True, text=True).stdout
pos = 0
raw = blob.encode()
for p in kept:
    end = raw.index(b"\n", pos)
    size = int(raw[pos:end].split()[2])
    row = json.loads(raw[end + 1:end + 1 + size])
    pos = end + 2 + size
    if not stands(row["anchor"], row["old"]):
        stale.append((p, row["old"].strip()[:150]))
print(f"RESULT kept_in_changed_files={len(kept)} stale={len(stale)}")
for p, line in stale[:25]:
    print("  ", p.split("mutation_ledger/")[1], "|", line)
