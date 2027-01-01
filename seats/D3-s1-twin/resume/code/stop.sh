export HOME=@ROOT@ TMPDIR=@BOX@/tmp
bash @ROOT@/bin/restart.sh
sleep 2
echo "runner processes left:"
ps -u runner -o args= | grep -c "bin/d3_runner.py"
ps -u runner -o args= | grep "bin/d3_runner.py\|bin/reprove.py\|bin/nullp.py" | cut -c1-150
cd @ROOT@/repo
grep -n "first_fail\|early\|def killed\|def drive_one\|def run_script\|def run_mutant\|def apply\|def mutate\|Popen" tests/mutation_table.py | head -60
grep RESULT @ROOT@/work/logs/nothing 2>/dev/null
