#!/bin/bash
# Finding D14-s1-04. Own harness: a stub GitHub that KEEPS a thread and would serve it to any reader; app_comment.sh is run n times.
# Metric: comments on the thread carrying one verdict line at one head after n runs, and thread reads made before each POST.
# Run (repo root): bash $HOME/verify-D14-1/v_post04.sh   No network, no real key: gh, curl, openssl are stubs.
# Arms: n=1 (null), n=3 same verdict, and a second verdict at another head (must be refused or posted by design).
set -u; R=$(pwd); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; mkdir "$W/b" "$W/id" "$W/t"
H=$(printf 'c%.0s' $(seq 40)); H2=$(printf 'd%.0s' $(seq 40)); export W H
echo 1 >"$W/id/identity-approver.appid"; echo STUB >"$W/id/identity-approver.pem"
cat >"$W/b/srv.py" <<'P'
import json,os,sys
W=os.environ['W'];f=W+'/thread.json';T=json.load(open(f)) if os.path.exists(f) else []
a=sys.argv[1:]
if a[0]=='gh':
    s=' '.join(a[1:]); open(W+'/gh.log','a').write(s+'\n')
    if 'pulls/7' in s: print(json.dumps({'state':'open','head':{'sha':os.environ['H']}}))
    elif 'issues/7/comments' in s: open(W+'/reads','a').write('r\n'); print(json.dumps(T))
    elif 'issues/comments/' in s: print(json.dumps([c for c in T if str(c['id']) in s][0]))
    else: sys.exit(9)
else:
    u=[x for x in a if x.startswith('https://')][0]
    if u.endswith('/installation'): print('{"id":9}')
    elif 'access_tokens' in u: print('{"token":"stub"}')
    elif u.endswith('issues/7/comments'):
        d=[x for x in a if x.startswith('@') and x.endswith('.json')]
        if not d: open(W+'/reads','a').write('r\n'); print(json.dumps(T)); sys.exit()
        c={'id':100+len(T),'body':json.load(open(d[0][1:]))['body'],'user':{'login':'hpo-approver[bot]','type':'Bot'}}
        T.append(c); json.dump(T,open(f,'w')); print(json.dumps(c))
P
printf '#!/bin/bash\nexec python3 %s/b/srv.py gh "$@"\n' "$W" >"$W/b/gh"; printf '#!/bin/bash\nexec python3 %s/b/srv.py curl "$@"\n' "$W" >"$W/b/curl"
printf '#!/bin/bash\ncase $1 in base64) base64|tr -d "\\n";; *) cat >/dev/null; printf S;; esac\n' >"$W/b/openssl"; chmod +x "$W"/b/*
export PATH="$W/b:$PATH" HPO_IDENTITY_DIR="$W/id" TMPDIR="$W/t"; : >"$W/reads"
n(){ python3 -c 'import json,sys,os;f=sys.argv[1]+"/thread.json";print(len(json.load(open(f))) if os.path.exists(f) else 0)' "$W"; }
printf 'Fix review: merge %s\n\nRESULT clean\n' $H >"$W/v.md"; printf 'Fix review: merge %s\n\nRESULT clean\n' $H2 >"$W/v2.md"
for i in 1 2 3; do bash "$R/tools/pr/app_comment.sh" o/r 7 "$W/v.md" >>"$W/out" 2>&1; echo "run $i rc=$? comments=$(n) thread_reads=$(wc -l <"$W/reads")"; done
echo "RESULT comments_after_3_runs=$(n)"; echo "RESULT thread_reads=$(wc -l <"$W/reads")"
bash "$R/tools/pr/app_comment.sh" o/r 7 "$W/v2.md" >>"$W/out" 2>&1; echo "stale-head verdict rc=$? comments=$(n)"
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; tail -4 "$W/out"
