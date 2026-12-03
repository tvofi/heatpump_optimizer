# each mutant applied to tools/pr/ci_predict.py in a detached worktree of the head; graders_self_test run; restored after
run(){ python3 -I -c 'import sys;sys.path.insert(0,"tools/pr");import ci_predict as c;from pathlib import Path;sys.exit(c.graders_self_test(Path(".")))' 2>&1 | grep -E "FAIL|failed|Error" | head -4; echo "rc=${PIPESTATUS[0]}"; }
echo "== unmutated"; run
echo "== M1 RUN_ENDS without ')'"; sed -i 's/^RUN_ENDS = ";&|)>\\n"/RUN_ENDS = ";\&|>\\n"/' tools/pr/ci_predict.py; grep -n '^RUN_ENDS' tools/pr/ci_predict.py; run; git checkout -q tools/pr/ci_predict.py
echo "== M2 quote-blind cut (old [^;&|\\n]*)"; python3 - <<'P'
p="tools/pr/ci_predict.py";s=open(p).read()
s=s.replace('    lex = shlex.shlex(tail','    tail = re.split(r"[;&|\\n]", tail)[0].split(">")[0]\n    return tuple(shlex.split(tail))\n    lex = shlex.shlex(tail',1);open(p,"w").write(s)
P
run; git checkout -q tools/pr/ci_predict.py
echo "== M3 grader_runs ignores GRADER_EXEMPT_PROGS"; sed -i 's/            and Path(prog).name not in GRADER_EXEMPT_PROGS\]/            ]/' tools/pr/ci_predict.py; git diff --stat; run; git checkout -q tools/pr/ci_predict.py
echo "== M4 grader_gaps ignores GRADER_EXEMPT_PROGS"; sed -i 's/for job, prog, argv in runs if Path(prog).name not in GRADER_EXEMPT_PROGS/for job, prog, argv in runs/' tools/pr/ci_predict.py; git diff --stat; run; git checkout -q tools/pr/ci_predict.py
