import subprocess, sys, os, time
sys.path[:0]=['<home>/wt-head/tests','<home>/wt-head/tests/hastub']
from harness import Results
R = Results('p')
subprocess.Popen([sys.executable,'-c','import time;time.sleep(200)'])
time.sleep(200)
sys.exit(R.close('P'))
