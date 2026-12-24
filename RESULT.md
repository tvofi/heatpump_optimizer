# main-47d1ccda-e closures check (part e)
head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
stage=no-copies
published-at=2026-12-24T01:01:47Z
## commands and rc
- `pip install -q --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt` -> rc=0 (log: /root/result-47d1ccda-e/log/install-deps.txt)
- `python3 tests/host_probe.py` -> rc=0 (log: /root/result-47d1ccda-e/log/host-probe.txt)
- `python3 tests/env_drift.py --install-merge-driver` -> rc=0 (log: /root/result-47d1ccda-e/log/merge-driver.txt)
- `env GOLDEN_REF=957fc661c1dac3969162e424fc1157738c600bd5 ./tests/derive_closures.sh --out-dir /root/result-47d1ccda-e/closures --record-only` -> rc=0 (log: /root/result-47d1ccda-e/log/re-record.txt)
- `env PYTHONPATH=tests/hastub python3 -u tests/closure.py check --in-dir /root/result-47d1ccda-e/closures` -> rc=0 (log: /root/result-47d1ccda-e/log/check.txt)
- `env PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` -> rc=0 (log: /root/result-47d1ccda-e/log/no-copies.txt)
## FAIL lines
## card.mjs first failing check
VERDICT: PASS
