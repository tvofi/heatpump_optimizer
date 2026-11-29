# Same-size rewrite of an imported module inside one mtime second: the child reads the stale .pyc.
D=$(mktemp -d); cd "$D"
printf 'LIMIT = 3\n' > cs_mod.py; python3 -c 'import cs_mod; print("first import", cs_mod.LIMIT)'
printf 'LIMIT = 4\n' > cs_mod.py; python3 -c 'import cs_mod; print("same second, same size ->", cs_mod.LIMIT)'
echo "null control: PYTHONDONTWRITEBYTECODE=1"
D2=$(mktemp -d); cd "$D2"
printf 'LIMIT = 3\n' > cs_mod.py; PYTHONDONTWRITEBYTECODE=1 python3 -c 'import cs_mod; print("first import", cs_mod.LIMIT)'
printf 'LIMIT = 4\n' > cs_mod.py; PYTHONDONTWRITEBYTECODE=1 python3 -c 'import cs_mod; print("same second, same size ->", cs_mod.LIMIT)'
