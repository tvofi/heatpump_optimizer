# hotfix 1111 nightly r1 (attempt 2, venv), head 631e2c4d, main 638ef80f
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
apt libturbojpeg0 rc=100
pip scipy threadpoolctl rc=0
nightly_ha rc=1 seconds=1
publish rc=0
attempt2: venv fallback
apt2 libturbojpeg0 rc=100
venv rc=0
pip homeassistant==2026.12.3 rc=0
nightly_ha(venv) rc=1 seconds=0
## real FAIL lines (controls a<N>/hb excluded)

## log summary (last 2 lines)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/opt/hpo/seed.json'
VERDICT: FAIL
