import subprocess, sys, shutil, pathlib
root = pathlib.Path(sys.argv[1]); f = root/"tools/audit/seat/churn_guard.py"; orig = f.read_text()
M = {
 "tail_head": ("return out.strip()[-TAIL:]", "return out.strip()[:TAIL]"),
 "git_read_rc_gt1": ("    if rc:\n        raise Unreadable(f\"{what}: {tail(out)}\")", "    if rc > 1:\n        raise Unreadable(f\"{what}: {tail(out)}\")"),
 "pages_keyerror_only": ("except (ValueError, KeyError, TypeError) as e:\n            raise Unreadable(f\"{what}", "except (ValueError,) as e:\n            raise Unreadable(f\"{what}"),
 "nodriver_drop_text": ('"set", "text", "binary", "")', '"set", "binary", "")'),
 "nodriver_drop_binary": ('"set", "text", "binary", "")', '"set", "text", "")'),
 "nodriver_drop_set": ('"unset", "set", "text"', '"unset", "text"'),
 "held_drop_qg": ("if q != n and qg and qg != gid", "if q != n and qg != gid"),
 "held_drop_neq_n": ("if q != n and qg and qg != gid", "if qg and qg != gid"),
 "cp_gid_none": ('"cp": int(gid is not None and ', '"cp": int('),
 "deps_gid_guard": ("if gid and gid in (g.get(\"after\") or [])", "if gid in (g.get(\"after\") or [])"),
 "mainmerge_rc_ne": ('parents[1], f"{TMP_REF}/main"])[0] == 0', 'parents[1], f"{TMP_REF}/main"])[0] != 1'),
 "failed_window_created": ("if c[3] and c[1] >= max(created, now - WINDOW_S)", "if c[3] and c[1] >= now - WINDOW_S"),
 "checkruns_pick": ('lambda got: got["check_runs"])', 'lambda got: got)'),
 "pages_bound_le": ("if len(got) < 100:\n            return items", "if len(got) <= 100:\n            return items"),
}
res = []
for k,(a,b) in M.items():
    n = orig.count(a)
    if n != 1: res.append(f"{k} NOSITE count={n}"); continue
    f.write_text(orig.replace(a,b))
    p = subprocess.run([sys.executable,"-I",str(f),"--self-test"],capture_output=True,text=True,cwd=root)
    fails=[l.strip() for l in p.stdout.splitlines() if l.strip().startswith("FAIL")][:2]
    res.append(f"{k} {'KILLED' if p.returncode else 'SURVIVED'} rc={p.returncode} {fails}")
f.write_text(orig)
print("\n".join(res))
