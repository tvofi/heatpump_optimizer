#!/bin/bash
cd /tmp/rv
env PYTHONPATH=tests/hastub timeout 200 python3 -c "import os, sys, importlib.util as u; sys.path[:0] = ['tests/hastub', 'tests', '.']; from harness import Results; s = u.spec_from_file_location('worker_deadlines', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); R = Results('worker deadlines'); m.run(R, os.getpid()); sys.exit(R.close('WORKER DEADLINE CHECKS'))" tests/worker_deadlines.py 2>&1 | grep -E "FAIL|PASSED|FAILED|Error" | head -12
echo "K rc=${PIPESTATUS[0]}"
