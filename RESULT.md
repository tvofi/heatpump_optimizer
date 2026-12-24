VERDICT: FAIL
head=7f314b7a85cc8a7ed239149f5824a1ac7180a1e4
target=69b4891c5a569e4a2a6a4a7856c1bfb83877217b
main=c9c5b96f4fc1dfcf5918245b6e50f6ba1caebd75
tree=6cab3fe0c18d4e903d88f283c8d06635247f3fc3

## Planned commands
- `python3 tests/class_ratchet.py`: s1a rc=0
- `python3 tests/entities.py`: s1b rc=0
- `python3 tests/harness_headers.py`: s1c rc=0
- `python3 tests/structure.py`: s2 rc=0
- `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh`: s3 rc=1

## FAIL lines
FAIL s3 rc=1: GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh
