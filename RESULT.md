# RESULT ciproxy-batchd-4a44a6f3-features

VERDICT: PASS

head=4a44a6f34277cbe03b5208247b718418bf136c6e
target=tests/features.py whole, detached at head (no merge)
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=6ef396e50255b3f1356baecf33db7fe6151d0f5f
env=python3.14 venv, pip install --require-hashes -r tests/requirements-ci.txt, PYTHONPATH=tests/hastub, homeassistant not installed

## Planned commands
- venv-install rc=0+0 seconds=7
- features.py rc=0 seconds=1068

features.py rc=0 seconds=1068

## Checks
- 6651 ok lines; 0 FAIL verdict lines; 0 uncaught top-level tracebacks; 24 tracebacks printed inside ok checks (expected logged exceptions).
- The three 'FAIL' substrings are inside check descriptions (e.g. 'the ratchet FAILS on an improvement'), not verdicts.

Logs: logs/features.log, logs/pip.log, logs/venv.log (host paths replaced).
