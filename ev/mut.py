"""Reviewer's targeted mutants at the head: one edit each, own hard-linked tree, killer = the harness's --self-test."""
import subprocess,sys,os,shutil
from concurrent.futures import ThreadPoolExecutor
W=os.path.expanduser('~/wt'); M=os.path.expanduser('~/mut'); F='dev/audit/harnesses/r12_d14_gh_inputs.py'
src=open(f'{W}/{F}').read()
E={'NULL':('import argparse','import argparse'),
# prior round's reviewer mutants, re-anchored
'R_slice_trunc':('if isinstance(total, int) and total > len(items):','if False:'),
'R_matches_merged':('pid == merged_pid if pid and merged_pid else None','False'),
'R_timeout_last':('if livehead.canceller(first) == "timeout" and len(cj) > 1:','if False:'),
'R_live_heads':('row["live_open_heads"] = heads','row["live_open_heads"] = []'),
'R_window_stop':('if upd and parse_iso(upd) < since_dt:','if False:'),
'main_graded':('sorted(set(reddened) - MAIN_GRADED_CHECKS)','sorted(set(reddened))'),
# F1
'F1_heads_unread':('main_sha, t, head_shas)','main_sha, t, [])'),
'F1_landed_off':('            if why is not None:\n                item.update(orphaned=False','            if False:\n                item.update(orphaned=False'),
'F1_unread_heads_false':('elif unread_heads:','elif False:'),
'F1_unread_not_reported':('        unread(f"open-head:','        (lambda *a: None)(f"open-head:'),
'F1_after_until':('elif committed > until_dt:','elif False:'),
'F1_young':('ORPHAN_MIN_AGE_H * 3600:','-1:'),
'F1_closed_any_time':('p["closed_at"] and parse_iso(p["closed_at"]) >= committed','p["closed_at"]'),
'F1_no_body':('elif body is None:','elif False:'),
'F1_repair_update':('"update" if all(behind) else "review"','"review"'),
'F1_repair_opener':('"opener" if not opened else','"opener" if False else'),
'F1_name_pr':('names = (f"fix/{topic}", f"fix/{topic}-pr")','names = (f"fix/{topic}",)'),
'F1_no_fetch':('if lacking and self.call(*fetch, *lacking)[0] != 0:','if False:'),
'F1_no_fetch_fallback':('                self.call(*fetch, sha)','                pass'),
# F2
'F2_no_run_green':('        return "no_run"','        return "green"'),
'F2_unfinished_green':('        return "unfinished"','        return "green"'),
'F2_cancelled_green':('return "red" if concl in FAIL_CONCLUSIONS else str(concl)','return "red" if concl in FAIL_CONCLUSIONS else "green"'),
'F2_red_green':('return "red" if concl in FAIL_CONCLUSIONS else str(concl)','return "green"'),
'F2_examined_all':('row["examined"] = readings["measured"]','row["examined"] = len(row["items"])'),
'F2_nomerge':('"no_runs_at_merge" if not m_latest','"no_runs_at_merge" if False'),
'F2_unproven_count':('            unproven_total += 1','            pass'),
# F4 and class members
'F4_exit':(' or any(r.get("not_reached") for r in report["rows"].values()))',')'),
'C_rebuy_unresolved':('elif pid is None or prev[1] is None:','elif False:'),
'C_same_head':('if r_sha is not None and r_sha == prev[0]:','if False:'),
'C_undated':('undated += sum(','undated += 0 * sum('),
'C_unfinished_lost':('lost = None if not finished else','lost = '+'None if False else'),
'C_unread_cancel':('sum(r["by"] != "unread" for r in classified)','len(classified)'),
'C_unattributed':('sum(r["live"] and r["by"] == "unattributed" for r in classified)','0'),
'C_window_cut':('if window_cut and name in PR_WINDOW_ROWS:','if False:')}
def go(k):
    a,b=E[k]; assert src.count(a)==1,(k,src.count(a))
    d=f'{M}/{k}'; subprocess.run(['cp','-al',W,d],check=True)
    os.unlink(f'{d}/{F}'); open(f'{d}/{F}','w').write(src.replace(a,b))
    p=subprocess.run([sys.executable,'-I',F,'--self-test'],cwd=d,capture_output=True,text=True)
    shutil.rmtree(d); return k,p.returncode,p.stdout.strip().splitlines()[-1:] ,(p.stderr.strip().splitlines()[-1:])
for k,(a,b) in E.items(): assert src.count(a)==1,(k,src.count(a))
with ThreadPoolExecutor(4) as x:
    for k,rc,o,e in x.map(go,E): print('SURVIVED' if rc==0 else 'KILLED',k,o,e)
