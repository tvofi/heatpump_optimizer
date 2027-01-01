#!/bin/bash
# V1: re-run the finders' harnesses as their headers say, with and without --perturb. Run from the baseline root.
# usage: PATH=$HOME/venv-ci/bin:$PATH bash $HOME/verify-D17-2/v1_reruns.sh   (4 at a time)
O=$HOME/verify-D17-2/v1; cd $HOME/audit-r13-baseline; export PYTHONPATH=tests/hastub
S=dev/audit/rounds/round13/D17
{ for f in 1 2 3 4 5 6 7; do echo "F$f $S/s3/h_findings.py F$f"; echo "F${f}p $S/s3/h_findings.py F$f --perturb"; done
  for h in h6_finding_probes h1_services_schema_and_auth h2_services_e2e h3_entities_e2e h4_blueprints_e2e h5_deep_edge_cases; do echo "$h $S/s3-twin/$h.py"; done; } |
xargs -P4 -L1 sh -c 'n=$0; python3 "$@" > '$O'/$n.out 2>&1; echo "rc=$?" >> '$O'/$n.out'
echo ALLDONE
