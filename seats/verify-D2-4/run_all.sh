cd $HOME/audit-r13-baseline; export PYTHONPATH=tests/hastub:custom_components:tests:$HOME/verify-D2-4
for h in cop tank swap draw sysid apert; do ( s=$(date +%s); $HOME/venv-ci/bin/python3 $HOME/verify-D2-4/v_$h.py > $HOME/verify-D2-4/v_$h.log 2>&1; echo "v_$h rc=$? $(($(date +%s)-s))s" ) & done; wait
