#!/usr/bin/env python3
"""D14 R12 detector, class N-orphaned-handoff (instrument class, static arm).

Property: every obligation an instrument records is enumerated until it is
closed. In this tree obligations go through tools/audit/seat/ledger.py: a
kind must be in ledger.KINDS (else ledger refuses it, it is never stored and
never enumerated); a DERIVED kind is recomputed every pass by its producer, so
it cannot orphan; an EVENT kind persists until closed, so it needs a closer:
PR-keyed (ledger.PR_KEYED, closed in the fold on the PR's state) or a
`close <kind>` writer somewhere in the instruments. A handoff ref family must
have an arm (ledger.ARMS) mapping it to a kind.

Seams    = every obligation kind an instrument writes (`ledger_open <kind>`,
           `level_line <kind>` in shell; `ledger.py open <kind>` or
           ["open", "<kind>"] on a line naming the ledger in Python/JS, tools/ and
           .claude/workflows/, selftests and fixtures excluded), every kind in
           ledger.KINDS, and every refs/heads/<ns>/ handoff family a tool
           pushes (handoff, handoff-body, design, design-verdict, review,
           probe, handoff-wip).
instance = a written kind absent from KINDS; an EVENT kind with no closer; a
           pushed handoff family with no ARMS entry.
guarded  = a derived kind, a PR-keyed event, an event with a close writer, or
           a family with an arm.
na       = a KINDS entry no instrument outside ledger.py names (a dead kind:
           nothing writes it, so nothing can be stranded under it).
Count key: the instruments' source text (writers) and ledger.py's own tables
(imported), not the live ref namespace.
NOT covered: the live three-juncture predicate over origin's refs (a
handoff-body ref, no pull request at fix/<t>, not landed, older than the
window) needs the pull-request list from GitHub, which this seat may not read.
Run (from a tree root):
  python3 <abs>/detect.py --repo <tree>
"""
import importlib.util
import os
import re
import sys

args = sys.argv[1:]
REPO = os.path.abspath(args[args.index("--repo") + 1] if "--repo" in args else ".")
LEDGER = os.path.join(REPO, "tools", "audit", "seat", "ledger.py")

spec = importlib.util.spec_from_file_location("hpo_ledger_under_test", LEDGER)
L = importlib.util.module_from_spec(spec)
sys.argv = [LEDGER]
spec.loader.exec_module(L)
KINDS, PR_KEYED, ARMS = L.KINDS, set(L.PR_KEYED), {p for p, _ in L.ARMS}

SH_OPEN = re.compile(r"^[^#\n]*\b(?:ledger_open|level_line) ([a-z][a-z-]+) ", re.M)
PY_OPEN = re.compile(r"""ledger(?:\.py)? open ([a-z][a-z-]+) |["']open["'],\s*["']([a-z][a-z-]+)["']""")
CLOSE = re.compile(r"""(?:ledger(?:\.py)?["']?,?\s*["']?close["']?,?\s*["']?|ledger\.py close |\bclose )([a-z][a-z-]+)""")
PUSH = re.compile(r"refs/heads/(handoff|handoff-body|design|design-verdict|review|probe|handoff-wip)/")
SKIP = re.compile(r"(selftest|self_test|_mutants|fixtures/|/instruments/|\.md$|__pycache__)")


def files():
    for root in ("tools", os.path.join(".claude", "workflows")):
        for dp, dn, fn in os.walk(os.path.join(REPO, root)):
            dn[:] = sorted(d for d in dn if d != "__pycache__")
            for f in sorted(fn):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, REPO)
                if f.endswith((".sh", ".py", ".mjs", ".js")) and not SKIP.search(rel):
                    yield rel, open(p, encoding="utf-8", errors="replace").read()


def main():
    written, closers, families, named = {}, set(), {}, set()
    for rel, s in files():
        is_ledger = rel.endswith("tools/audit/seat/ledger.py")
        if not is_ledger:
            # strip ledger.py's self-test strings: only production writers count
            for m in SH_OPEN.finditer(s) if rel.endswith(".sh") else ():
                written.setdefault(m.group(1), f"{rel}:{s.count(chr(10), 0, m.start()) + 1}")
            if rel.endswith((".py", ".mjs", ".js")):
                for m in PY_OPEN.finditer(s):
                    line = s[s.rfind("\n", 0, m.start()) + 1:s.find("\n", m.end())]
                    if "ledger" not in line:  # only a call of the ledger opens an obligation
                        continue
                    k = m.group(1) or m.group(2)
                    written.setdefault(k, f"{rel}:{s.count(chr(10), 0, m.start()) + 1}")
            for m in CLOSE.finditer(s):
                line = s[s.rfind("\n", 0, m.start()) + 1:s.find("\n", m.end())]
                if "ledger" in line:
                    closers.add(m.group(1))
            for k in KINDS:
                if re.search(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", s):
                    named.add(k)
        if "push" in s:
            for m in PUSH.finditer(s):
                line = s[s.rfind("\n", 0, m.start()) + 1:s.find("\n", m.end())]
                if "push" in line:
                    families.setdefault(m.group(1), f"{rel}:{s.count(chr(10), 0, m.start()) + 1}")
    rows = []
    for k in sorted(set(written) | set(KINDS)):
        where = written.get(k, "ledger.py KINDS")
        if k not in KINDS:
            rows.append(("instance", where, f"kind {k}", "written but not in ledger.KINDS: refused, never stored or enumerated"))
        elif KINDS[k] == "derived":
            if k in named or k in written:
                rows.append(("guarded", where, f"kind {k}", "derived: recomputed every pass"))
            else:
                rows.append(("na", where, f"kind {k}", "derived kind no instrument names (dead)"))
        elif k in PR_KEYED:
            rows.append(("guarded", where, f"kind {k}", "event, PR-keyed: closed in the fold on the PR's state"))
        elif k in closers:
            rows.append(("guarded", where, f"kind {k}", "event with a close writer"))
        else:
            rows.append(("instance", where, f"kind {k}", "event kind with no closer: stands open for ever"))
    for ns, where in sorted(families.items()):
        ok = f"refs/heads/{ns}/" in ARMS
        rows.append(("guarded" if ok else "instance", where, f"family refs/heads/{ns}/",
                     "ledger.ARMS maps it to a kind" if ok else "pushed handoff family with no ledger arm"))
    for v, where, what, why in rows:
        print(f"{v:8} {where}  {what}  ({why})")
    inst = sum(r[0] == "instance" for r in rows)
    na = sum(r[0] == "na" for r in rows)
    print(f"RESULT guarded={len(rows) - inst - na} dead_na={na}")
    print(f"RESULT seams={len(rows)} instances={inst}")


if __name__ == "__main__":
    main()
