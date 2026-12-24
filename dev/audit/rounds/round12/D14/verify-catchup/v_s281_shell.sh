#!/usr/bin/env bash
# Verifier, D14-s2-81. Metric: exit status of the N-staleness detector string, passed whole to a shell from the root.
# Run: bash dev/audit/rounds/round12/D14/verify-catchup/v_s281_shell.sh
# Arms: recorded (ledger text), header (the PYTHONPATH the script's own docstring names), gate (ratchet.py's run()).
# Expected: recorded=1, header=0, gate=0; exact. Moves: the header's path in place of the ledger's.
cd "$(dirname "$0")/../../../../../.." || exit 2
unset PYTHONPATH; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cmd=$(python3 -I -c 'import json;print(json.load(open("dev/audit/config/bugclasses.json"))["N-staleness"]["detector"])')
echo "ledger: $cmd"
bash -c "$cmd" >/dev/null 2>/tmp/v281.$$; echo "RESULT recorded=$? rc ($(tail -1 /tmp/v281.$$))"; rm -f /tmp/v281.$$
bash -c "${cmd/tests\/hastub/tests/hastub:custom_components}" >/dev/null 2>&1; echo "RESULT header=$? rc"
python3 -I -c 'import sys; sys.path.insert(0,"tools/audit/classes"); import ratchet
p=ratchet.run({"enumerator":"tools/audit/classes/n_staleness.py"}); print("RESULT gate=%d rc" % getattr(p,"returncode",-1))' || echo "RESULT gate=unmeasured"
