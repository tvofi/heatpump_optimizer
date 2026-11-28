import subprocess, shutil, sys, pathlib
W = pathlib.Path("/root/wt")
F = W / "tools/audit/seat/session_yield.py"
R = W / "tools/policy/role_pack.py"
M = [
 (F, "    if rc in (126, 127):\n        return \"not-run\"\n", ""),
 (F, "rc in WAIT_CODES.get(instrument, ())", "False"),
 (F, "(\"marked at exit 0\" if MARKER.search(out) else \"pass\")", "\"pass\""),
 (F, "nxt.get(\"rc\") == 0 and edited", "nxt.get(\"rc\") == 0"),
 (F, " or any(OVERRIDES.search(c) for c in pushes)", ""),
 (F, "                if not last:\n                    ev[\"row\"] = \"masked\"\n                elif", "                if"),
 (F, "                hook = HOOK.match(text) if err else None\n", "                hook = None\n"),
 (F, "            w[\"status\"] = notified.get(w[\"id\"], w[\"status\"])", "            pass"),
 (F, "counts[c][k] if read[c] else 'NO-READ'", "counts[c][k]"),
 (F, "collections.Counter(dict.fromkeys(rules, 0))", "collections.Counter()"),
 (F, "if not (since <= t and (not until or t < until)):", "if False:"),
 (F, "if i >= 0 and (since <= stamp or not stamp) and (not until or stamp < until):", "if i >= 0:"),
 (F, "not (t == \"&\" and prev.endswith((\">\", \"<\")))", "True"),
 (F, "    while w and Path(w[0]).name in WRAPPERS:", "    while False:"),
 (F, "    if TRACEBACK in out:\n        return \"crash\"\n", ""),
 (F, "    if rc == 2 and out.lstrip(\"\\n\").startswith(\"usage:\"):\n        return \"usage\"\n", ""),
 (F, "for path in [main, *subs]:", "for path in [main]:"),
 (F, "        elif inp.get(\"run_in_background\"):\n                    ev[\"row\"] = \"unread\"\n", "        "),
 (F, "                if any(w[:1] == [\"git\"] and \"push\" in w[1:4] for w in bare):\n                    events.append({\"kind\": \"push\", \"cmd\": cmd})\n", ""),
 (F, "    if w and re.fullmatch(INTERPRETERS, Path(w[0]).name):", "    if False:"),
 (F, "DEFERRED_ALL = frozenset({75})", "DEFERRED_ALL = frozenset()"),
 (F, "        raise Refusal(f\"{repo} is no git checkout", "        return set()\n        raise Refusal(f\"{repo} is no git checkout"),
 (R, "    errs += [f\"{rel}: framed {got_paths.count(rel)} times\" for rel in dict.fromkeys(got_paths)\n             if got_paths.count(rel) > 1]\n", ""),
]
for i,(f,a,b) in enumerate(M):
    src = f.read_text()
    if src.count(a) != 1:
        print(f"M{i} NOMATCH count={src.count(a)} {a[:50]!r}"); continue
    f.write_text(src.replace(a,b))
    cmd = ["python3","-I",str(f),"--self-test"] if f==F else ["python3","-I",str(f),"--self-test"]
    p = subprocess.run(cmd, cwd=W, capture_output=True, text=True)
    f.write_text(src)
    fails = [l.strip() for l in p.stdout.splitlines() if "FAIL" in l]
    print(f"M{i} {f.name} rc={p.returncode} {'KILLED' if p.returncode else 'SURVIVED'} fails={len(fails)} {a.strip()[:60]!r}")
    for l in fails[:2]: print("    ", l[:140])
    if p.returncode and not fails: print("    ", (p.stdout+p.stderr).strip().splitlines()[-1][:160])
