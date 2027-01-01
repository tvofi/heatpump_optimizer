"""D11-s4-01, own harness. Run from the s4 worktree root: PYTHONPATH=tests/hastub python3 ~/verify-D11-2/v_agy.py
Metric: of 6 failure modes, those after which the server-side ruleset (a file a `gh` shim on PATH keeps) is not active while
(a) the process exits 0, or (b) any output line claims `restored to active`. run_admin_merge is called with its OWN default_run,
so real processes and exit codes; only the three network pre-condition readers are replaced."""
import json, os, pathlib, subprocess, sys, tempfile, time, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
H = "a" * 40
CH = f'''import sys; sys.path.insert(0,"{SEAT}")
import agy_cloud_admin_merge as m, pathlib
m.fetch_main=lambda *a,**k:None; m.verify_verdict=lambda *a,**k:"{H}"
m.classify_ciproxy_merge=lambda *a,**k:dict(ci_source="ciproxy",receipt_ref="r",receipt_head="{H}",carried_from=None)
m.check_reviews=lambda *a,**k:dict(approvals_at_head=["x"],owner_approval=True,code_owned=[])
t=pathlib.Path(sys.argv[1]); m.run_admin_merge("x/r",1,"{H}",7,[],t,t); sys.exit(0)'''
GH = r'''S=$D/enf; n=$D/puts
case "$*" in
 "pr view"*) echo '{"number":1,"title":"Fix x","body":"","headRefOid":"HHH","state":"OPEN","isDraft":false,"mergeStateStatus":"CLEAN"}';;
 *"-X PUT"*) w=$(python3 -c 'import json,sys;print(json.load(sys.stdin)["enforcement"])'); echo $w >>$n
   if [ $w = active ]; then case $ARM in put_502|merge_and_put_fail) echo "HTTP 502" >&2; exit 1;; put_noeffect) exit 0;;
     transient) [ $(grep -c active $n) -gt 1 ] || { echo "HTTP 502" >&2; exit 1; };; esac; fi
   echo $w >$S;;
 "pr merge"*) [ $ARM = merge_and_put_fail ] && { echo no >&2; exit 1; }; case $ARM in sigterm|sighup) touch $D/inmerge; sleep 5;; esac;;
 api*) echo "{\"name\":\"n\",\"target\":\"branch\",\"enforcement\":\"$(cat $S)\",\"conditions\":{},\"rules\":[],\"bypass_actors\":[]}";;
esac
exit 0
'''.replace("HHH", H)
a = b = 0; null = None
for arm in ("none", "put_502", "put_noeffect", "transient", "merge_and_put_fail", "sigterm", "sighup"):
    with tempfile.TemporaryDirectory() as t:
        d = shim(t + "/bin", "gh", GH); (pathlib.Path(t) / "enf").write_text("active\n"); (pathlib.Path(t) / "puts").write_text("")
        (pathlib.Path(t) / "tools/pr").mkdir(parents=True); (pathlib.Path(t) / "tools/pr/preflight.sh").write_text('echo "  clean    no refusal"\n')
        e = env(t, PATH=f"{d}:{os.environ['PATH']}", D=t, ARM=arm)
        p = subprocess.Popen([PY, "-c", CH, t], env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if arm.startswith("sig"):
            while not os.path.exists(t + "/inmerge"): time.sleep(.05)
            p.send_signal(signal.SIGTERM if arm == "sigterm" else signal.SIGHUP)
        o, er = p.communicate(timeout=30); enf = open(t + "/enf").read().strip(); said = "restored to active" in o + er
        puts = open(t + "/puts").read().split()
        print(arm, "rc", p.returncode, "ruleset", enf, "claims-restored", said, "puts", puts, "| stderr:", er.strip().split("\n")[0][:80])
        if arm == "none": null = int(enf != "active")
        else: a += enf != "active" and p.returncode == 0; b += enf != "active" and said
print(f"RESULT exit0_unprotected={a} of 6\nRESULT claims_restored_unprotected={b} of 6\nRESULT null={null}"); tail()
