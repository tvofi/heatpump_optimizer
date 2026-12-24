set -euo pipefail
python3 -I tools/audit/fold_ledger.py --self-test
python3 -I tools/audit/fold_ledger.py check
