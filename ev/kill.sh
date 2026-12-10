set -e
P=$(mktemp)
PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --emit-prelude $P 'R.section("#1067 W1067-G4' 'R.section("#1910 SW-1' >/dev/null
PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open('$P').read())" 'R.section("#1067 W1067-G4' 'R.section("#1910 SW-1'
