import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); f = wt / "tools/audit/seat/churn_guard.py"
orig = f.read_text()
M = {
 # the delta's new helpers
 "nodriver_set": ('NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")', 'NO_DRIVER = ("unspecified", "unset", "text", "binary", "")'),
 "nodriver_text": ('NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")', 'NO_DRIVER = ("unspecified", "unset", "set", "binary", "")'),
 "nodriver_binary": ('NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")', 'NO_DRIVER = ("unspecified", "unset", "set", "text", "")'),
 "nodriver_unset": ('NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")', 'NO_DRIVER = ("unspecified", "set", "text", "binary", "")'),
 "attr_rc": ('attr[path] = rc == 0 and o.strip()', 'attr[path] = o.strip()'),
 "tail_head": ('return out.strip()[-TAIL:]', 'return out.strip()[:TAIL]'),
 "tail_tail_short": ('TAIL = 120', 'TAIL = 60'),
 "pages_catch_narrow": ('except (ValueError, KeyError, TypeError) as e:', 'except ValueError as e:'),
 "pages_rc_ignored": ('got = pick(json.loads(out)) if rc == 0 else None', 'got = pick(json.loads(out))'),
 "pages_le": ('        if len(got) < 100:\n            return items', '        if len(got) <= 100:\n            return items'),
 "pages_per_page": ('f"{path}per_page=100&page={page}"', 'f"{path}per_page=50&page={page}"'),
 "pages_noacc": ('        items += got\n', '        items = got\n'),
 "git_read_noraise": ('    if rc:\n        raise Unreadable(f"{what}: {tail(out)}")\n    return out', '    return out'),
 "standing_held_selfn": ('if q != n and qg and qg != gid', 'if qg and qg != gid'),
 "standing_held_nogroup": ('if q != n and qg and qg != gid', 'if q != n and qg != gid'),
 "standing_cp_none": ('"cp": int(gid is not None and ', '"cp": int('),
 "standing_dep_gid": ('if gid and gid in (g.get("after") or [])', 'if gid in (g.get("after") or [])'),
 "main_merge_true": ('main_merge = len(parents) == 2 and run(["git", "-C", checkout, "merge-base", "--is-ancestor",\n                                                    parents[1], f"{TMP_REF}/main"])[0] == 0', 'main_merge = len(parents) == 2'),
 "ownreds_tail": ('[-1][:TAIL]', '[-1][:5]'),
 "checkruns_name": ('f"check-runs {sha[:12]}"', 'f"check-runs"'),
 "failed_window": ('if c[3] and c[1] >= max(created, now - WINDOW_S)}', 'if c[3]}'),
 "failed_created": ('if c[3] and c[1] >= max(created, now - WINDOW_S)}', 'if c[3] and c[1] >= now - WINDOW_S}'),
}
try:
  for k,(a,b) in M.items():
    if orig.count(a) != 1:
        print(f"{k}: SITE-NOT-UNIQUE ({orig.count(a)})", flush=True); continue
    f.write_text(orig.replace(a,b))
    for p in f.parent.glob("__pycache__/churn_guard*"): p.unlink()
    p = subprocess.run([sys.executable,"-I",str(f),"--self-test"],capture_output=True,text=True,timeout=300,cwd=wt)
    fails = [l.strip() for l in p.stdout.splitlines() if l.lstrip().startswith("FAIL")]
    print(f"{k}: {'KILLED' if p.returncode else 'SURVIVED'} rc={p.returncode} {fails[:2]}", flush=True)
finally:
  f.write_text(orig)
