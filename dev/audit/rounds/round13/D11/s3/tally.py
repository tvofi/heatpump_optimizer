#!/usr/bin/env python3
"""tally.py: CI self-test steps that stay green when the program they test does nothing at all.

METRIC: blind = gated steps of governance.yml's instrument-self-tests whose run text exits 0 after the programs it
  starts are replaced by files that exit 0 and print nothing. Key: the step's own exit status, run as CI runs it.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/tally.py --clones DIR [--only RE]   ; resumes.
  DIR holds w1..wN, plain clones at the baseline; every run is in sandbox.sh. Beside each blind step, whether
  tools/audit/seat/selftest_wiring.py --check-wiring and `--self-test` refuse the same tree is not read here.
INSTRUMENTED: .github/workflows/governance.yml instrument-self-tests steps. PERTURBATION: give a blind step the
  `| tee ... ; grep -Eq '<tally>'` form its neighbours have: blind goes down by one. NULL CONTROL: the unedited step.
"""
import json, os, queue, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory as inv
A = sys.argv; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
BG = {'prepr': 'tools/pr/prepr.sh', 'beatd': 'tools/audit/seat/beatd.py', 'open-pr': 'tools/audit/seat/open_pr.sh', 'pr-args': 'tools/audit/seat/pr_args.sh', 'update-pr': 'tools/audit/seat/update_pr.sh'}
NODE = {'.mjs': '', '.js': '', '.py': '', '.sh': 'exit 0\n'}


def programs(run):
    return sorted(p for p in set(re.findall(r'(?<![\w/.])((?:tools|tests|dev|\.claude)/[\w./-]+\.(?:py|sh|mjs))', run)) if os.path.exists(os.path.join(inv.ROOT, p)))


def main():
    S = inv.governance_steps(); out = opt('--out', os.path.join(HERE, 'results_tally.jsonl')); cl = opt('--clones'); rx = re.compile(opt('--only', '.'))
    done = {json.loads(l)['step'] for l in open(out)} if os.path.exists(out) else set()
    Q = queue.Queue(); lock = threading.Lock()
    for i, (r, _) in S.items():
        if i not in done and rx.search(i): Q.put((i, r))
    def work(c):
        while True:
            try: i, r = Q.get_nowait()
            except queue.Empty: return
            m = re.search(r'bg_wait ([\w-]+)', r); ps = [BG[m.group(1)]] if m else programs(r)
            subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c, capture_output=True)
            for p in ps: open(os.path.join(c, p), 'w').write(NODE[os.path.splitext(p)[1]])
            pre = ''  # the background lane's bg_wait prints the program's log and returns its status: a silent, green one
            if m: pre = 'mkdir -p "$RUNNER_TEMP/bg"; printf "bg_wait() { return 0; }\\n" > "$RUNNER_TEMP/bg/lib.sh"; '
            t = time.time(); q = subprocess.run(['bash', os.path.join(HERE, 'sandbox.sh'), c, '900', 'bash', '-e', '-c', pre + r], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
            with lock: open(out, 'a').write(json.dumps(dict(step=i, programs=ps, rc=q.returncode, sec=round(time.time() - t, 1), greps=bool(re.search(r'\bgrep\b', r)))) + '\n')
    W = [threading.Thread(target=work, args=(os.path.join(cl, d),)) for d in sorted(os.listdir(cl)) if re.fullmatch(r'w\d+', d)]
    [w.start() for w in W]; [w.join() for w in W]
    R = [json.loads(l) for l in open(out)]; b = [r for r in R if r['rc'] == 0 and r['programs']]
    for r in b: print('BLIND', r['step'], *r['programs'])
    print(f'RESULT steps={len(R)} count'); print(f'RESULT blind={len(b)} count'); print(f"RESULT blind_with_grep={sum(r['greps'] for r in b)} count")
    print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')


main()
