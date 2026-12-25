# usage: cell.sh TOOLDIR TREE OUT [metric]
cd "$1" && timeout 900 bash -c 'ulimit -v 4194304; exec /usr/bin/time -v env PYTHONPATH=tests/hastub python3 -c "import sys,json; sys.path.insert(0,\"tools/audit/archscore\"); import vector; print(json.dumps(vector.measure(sys.argv[1], only={sys.argv[2]}), default=str))" "$0" "$1"' "$2" "${4:-hub_solve_writes}" > "$3" 2>&1
echo "rc=$?" >> "$3"
