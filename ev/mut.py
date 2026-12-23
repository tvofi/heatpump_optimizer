"""Reviewer's targeted mutants: one edit each, own tree copy, killer = the harness's --self-test."""
import subprocess,sys,os,shutil
from concurrent.futures import ThreadPoolExecutor
W=os.path.expanduser('~/wt'); M=os.path.expanduser('~/mut'); F='dev/audit/harnesses/r12_d14_gh_inputs.py'
src=open(f'{W}/{F}').read()
E={'NULL':('import argparse','import argparse'),
'is_read_guard':('if not gh_read.is_read(argv):','if False:'),
'cap':('if isinstance(total, int) and total >= cap:','if False:'),
'trunc':('if expected_total is not None and len(items) < expected_total:','if False:'),
'main_graded':('sorted(set(reddened) - MAIN_GRADED_CHECKS)','sorted(set(reddened))'),
'rebuy_same':('same_as_prev = pid is not None and prev_pid is not None and pid == prev_pid','same_as_prev = False'),
'oog':('if VERDICT_PREFIX_RE.match(first):','if False:'),
'landed':('landed = push == ["success"]','landed = True'),
'skip_anc':('if has_body and ancestor is not True and not matched_open:','if has_body and not matched_open:'),
'unknown_false':('            orphaned = None\n','            orphaned = False\n'),
'name_mismatch':('mismatch = r.get("name") != expected_name','mismatch = False'),
'R_slice_trunc':('if isinstance(total, int) and total > len(items):','if False:'),
'R_matches_merged':('"matches_merged_patch_id": (pid is not None and merged_pid is not None and pid == merged_pid)','"matches_merged_patch_id": False'),
'R_timeout_last':('if livehead.canceller(first) == "timeout" and len(cj) > 1:','if False:'),
'R_window_stop':('if upd and parse_iso(upd) < since_dt:','if False:'),
'R_live_heads':('live_open_heads.append({"pr": pr.get("number"), "ref": href, "sha": head.get("sha")})','pass'),
'R_inherited':('sorted(set(m_fail) - set(p_fail))','sorted(set(m_fail))')}
def go(k):
    a,b=E[k]; assert src.count(a)==1,(k,src.count(a))
    d=f'{M}/{k}'; subprocess.run(['cp','-r','--reflink=auto',f'{M}/base',d],check=True)
    open(f'{d}/{F}','w').write(src.replace(a,b))
    p=subprocess.run([sys.executable,'-I',F,'--self-test'],cwd=d,capture_output=True,text=True)
    shutil.rmtree(d); return k,p.returncode,p.stdout.strip().splitlines()[-1:] ,(p.stderr.strip().splitlines()[-1:])
with ThreadPoolExecutor(4) as x:
    for k,rc,o,e in x.map(go,E): print('SURVIVED' if rc==0 else 'KILLED',k,o,e)
