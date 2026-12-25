# From the repository root: bash proto/loop.sh TREE DIR. TREE: 6664c6cbdda3 with spike.patch and cure.patch on it. DIR: holds loop.py (853350e6:proto/loop.py),
# solve.py, rows.json and extra.json (48ec9c61:d12_no_worse/). Half-hour cycles, four processes: rows.json takes hours, extra.json about half an hour.
# proto/crossed.json (built by cross.py) is played the same way; COLD=2 makes the real day 2 K colder than every forecast. Zone groups: ROWS named groups.
for r in rows extra; do for k in 0 1 2 3; do python3 proto/cycles.py "$1" "$2/loop.py" "$2/solve.py" "$2/$r.json" "$2/$r.$k" $k/4 18750,alone 0.5 & done; wait; done
python3 proto/tables.py "$1" "$2/solve.py" "$2/rows.json,$2/extra.json" 18750 "$2"/rows.? "$2"/extra.?
