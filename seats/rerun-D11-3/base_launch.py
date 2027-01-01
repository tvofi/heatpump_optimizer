import os, subprocess
H = os.environ["HOME"]; D = H + "/rerun-D11-3"; T = H + "/audit-r13-D11-s7"
subprocess.run(["bash", H + "/seat.sh", "bg", "base", "bash", "-c",
    'PYTHONPATH=tests/hastub python3 tests/entities.py > "$HOME/rerun-D11-3/base_entities.out" 2>&1; git status --porcelain --untracked-files=no | grep -v "^ D" ; true'],
    cwd=T, check=True)
