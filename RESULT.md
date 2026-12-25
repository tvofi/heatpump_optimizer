head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
GOLDEN_REF=638ef80fdb1f990188cb8d0341f410251e81b5bf
job: ciproxy-4922-95d25817-cl-a (closures part a of #4922), comms topic ciproxy-4922-95d25817-cl-a
host: cloud CI-proxy seat; Linux, strace installed; OMP/OPENBLAS/MKL threads=1; PYTHONPATH=tests/hastub
setup: cloud-setup.sh --check OK (python3 /opt/hpo/venv-ci/bin/python3)
note: result ref renamed per orchestrator NOTE (ciproxy/clp-4922-95d25817-a)

Planned scripts:
tests/entities.py rc=0 seconds=3595

Command: GOLDEN_REF=<main> ./tests/derive_closures.sh --scripts-from <list of tests/entities.py> --out-dir <out-dir> --record-only
derive rc=0 seconds=3595
lane plan predicted 1882.2s; the recording took 3595s on this box.
tests/closures.json left untouched (--record-only).

No nonzero rc: no FAIL excerpts to publish.
Recordings: closures/entities.py.json, closures/entities.py.out
Log: run.log

VERDICT: PART-PASS
