cd $HOME/wt6 && eval "$(bash .claude/hooks/session-start.sh --env-lines)"; export PYTHONPATH="$PWD/tests/hastub"
for t in guard_pins features; do timeout 1500 python3 tests/$t.py > $HOME/m6_$t.log 2>&1; echo "$t rc=$? fails=$(grep -c '^ *FAIL' $HOME/m6_$t.log)"; grep -E '^ *FAIL' $HOME/m6_$t.log | grep -i -E 'holiday|comfort' | head -5 | cut -c1-200; done
echo M6-DONE
