#!/bin/bash
# runs the other own harnesses; usage: bash batch.sh <dir with probatio installed: pip install --target DIR probatio>
cd "$HOME/verify-D12-2" || exit 1
printf '%s\n' v03_tibber v05_universe v02_fee v71_slots v01b_dhw v73b_control seams | xargs -P 2 -I{} bash run1.sh {}
cd "$HOME/audit-r13-baseline" && PYTHONPATH=tests/hastub python3 "$HOME/verify-D12-2/v75_coords.py" "$1" > "$HOME/verify-D12-2/runs/v75_coords.log" 2>&1
