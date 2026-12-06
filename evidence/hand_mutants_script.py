import subprocess, sys, pathlib, shutil
wt = pathlib.Path(sys.argv[1]); f = wt / "tools/audit/seat/churn_guard.py"
orig = f.read_text()
M = {
 "cause_rr_first": ('    if "RR" in fired:\n        return "MAIN-ABSORB"\n', ''),
 "cause_autofix": ('if "LV" in fired and c["bot"]:', 'if False:'),
 "cause_review": ('if "B72" in fired or "B24" in fired:', 'if "B72" in fired:'),
 "score_cp30": ('30 * pr["cp"]', '20 * pr["cp"]'),
 "score_held2": ('2 * pr["held"]', '1 * pr["held"]'),
 "score_other3": ('3 * pr["other_dependents"]', '2 * pr["other_dependents"]'),
 "hold_owed": ('tails = ["hold-owed"] if pr["cp"] and why == "MAIN-ABSORB" else []', 'tails = []'),
 "hold_owed_cp": ('tails = ["hold-owed"] if pr["cp"] and why == "MAIN-ABSORB" else []', 'tails = ["hold-owed"] if why == "MAIN-ABSORB" else []'),
 "clear_unflag": ('            if m["flagged"]:\n                events.append', '            if False:\n                events.append'),
 "clear_closed": ('        if n not in new and m.get("flagged"):', '        if False:'),
 "page_loop": ('        if len(got) < 100:\n            break\n        page += 1\n    rc, out = run([sys.executable', '        break\n    rc, out = run([sys.executable'),
 "check_cache_complete": ('    if all(r.get("status") == "completed" for r in runs):', '    if True:'),
 "check_timed_out": ('in ("failure", "timed_out")', 'in ("failure",)'),
 "held_same_group": ('and gids[q["number"]] != gid', ''),
 "cp_rank": ('roster_lib.dispatch_rank(roster, gid, crit) <= roster_lib.RANK_TOP', 'roster_lib.dispatch_rank(roster, gid, crit) < roster_lib.RANK_TOP'),
 "cpd_count": ('"other_dependents": len(deps) - cpd', '"other_dependents": len(deps)'),
 "ledger_unreadable": ('            return tails + ["front-owed ledger-unreadable"]', '            raise'),
 "bot_author": ('min(after, key=lambda c: c[1])[2] == BOT', 'max(after, key=lambda c: c[1])[2] == BOT'),
 "verdict_exists_ref": ('        if f"refs/heads/verdict/{p[\'number\']}" in have:\n', '        if True:\n'),
 "main_merge_parent": ('git("merge-base", "--is-ancestor", parents[1], f"{TMP_REF}/main")[0] == 0', 'True'),
 "failed_window": ('if c[3] and c[1] >= max(created, now - WINDOW_S):', 'if c[3]:'),
 "rr_lo": ('if c[3] and c[1] >= lo\n', 'if c[3]\n'),
 "b24_cls_tiebreak": ('max(sorted(by.items()), key=lambda kv: kv[1], default=("", 0))', 'max(by.items(), key=lambda kv: kv[1], default=("", 0))'),
 "remind_max": ('m["remind"] = max(r, m["remind"])', 'pass'),
 "ack_firstline": ('if ln.strip() and not ln.startswith("mandate:")', 'if ln.strip()'),
}
try:
  for k,(a,b) in M.items():
    if orig.count(a) != 1:
        print(f"{k}: SITE-NOT-UNIQUE ({orig.count(a)})"); continue
    f.write_text(orig.replace(a,b))
    p = subprocess.run([sys.executable,"-I",str(f),"--self-test"],capture_output=True,text=True,timeout=300,cwd=wt)
    fails = [l for l in p.stdout.splitlines() if l.lstrip().startswith("FAIL")]
    print(f"{k}: {'KILLED' if p.returncode else 'SURVIVED'} rc={p.returncode} {fails[:2]}", flush=True)
finally:
  f.write_text(orig)
