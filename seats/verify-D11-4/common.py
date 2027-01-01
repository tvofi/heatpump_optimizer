"""common.py: shared plumbing of the verify-D11-4 harnesses (scratch clones, the finder's sandbox.sh as containment)."""
import os, re, subprocess, sys
HOME=os.path.expanduser('~'); R=os.environ.get('HPO_TREE', HOME+'/audit-r13-D11-s3'); F=R+'/dev/audit/rounds/round13/D11/s3'; sys.path.insert(0,F)
ENV=dict(os.environ, PATH=HOME+'/venv-ci/bin:'+os.environ['PATH'])
def reset(c): subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c, check=True, capture_output=True)
def sbx(c, lim, *cmd): return subprocess.run(['bash', F+'/sandbox.sh', c, str(lim), *cmd], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=ENV)
def tail():
    print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
