VERDICT: PART-PASS derive rc=1 pip rc=0
head=081d8b5b646fc96c039445dfc099a344581bb877 (checked out e99f8edad0a8fa456d93d75e94181a2c191a00bd, its child, plus cycle_surface_probe/)
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=6f2a57ea02
tree=42f254fa5bdc586ee8bb42f6e69b1abf9322c857

Planned commands:
  1. pip install --require-hashes -r tests/requirements-ci.txt (python 3.13)  rc=0
  2. tests/derive_closures.sh --out-dir <raw>  (full arm, Linux)            rc=1
  3. git diff tests/closures.json -> closures.diff                          rc=0

Full console text: run.log (paths of this box replaced with <repo>, <box>).
DONE
