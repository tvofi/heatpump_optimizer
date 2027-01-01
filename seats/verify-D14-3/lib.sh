# mk <dir>: a fresh committed copy of the measured worktree's HEAD (the worktree itself is never edited)
mk(){ rm -rf "$1"; mkdir -p "$1"; git -C $HOME/audit-r13-D14-s2 archive HEAD | tar x -C "$1"; (cd "$1"; git init -q; git add -A; git -c user.name=v -c user.email=v@example.invalid commit -qm base); }
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
P=custom_components/heatpump_optimizer
