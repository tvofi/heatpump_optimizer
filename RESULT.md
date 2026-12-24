# RESULT ciproxy-4845-b847a99a

head=b847a99ac23173b482815009779a281103141950
target=b847a99ac23173b482815009779a281103141950
main=f9d635d981b8afb2b3c771f0dd48fb6ca77b8244
tree=unknown
merged=not-merged

## Commands and rc
- checkout-head: rc=0
- env_drift-install-merge-driver: rc=0
- merge origin/main: rc=1 (CONFLICT)

## FAIL lines
FAIL merge origin/main: conflict in: tests/features_inputs.py 

VERDICT: FAIL (merge conflict with origin/main; no tests run)
