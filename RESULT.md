VERDICT: PASS

head=f75693c164aff7ef4fc01c9db6169f8f286d1551
main=659aa761a9d82437857193287e2270798c9fe431
merged-tree=e5c46ff0d06a585c83914ce8515e62464d332783
golden-ref=659aa761a9d82437857193287e2270798c9fe431

Planned commands (rc or NOT RUN):
install-merge-driver rc=0
merge origin/main rc=0
strace present: /usr/bin/strace
tests/arch_score.py rc=0
tests/arch_score_head.py rc=0
derive_closures.sh --record-only --single tests/arch_score.py rc=0
tests/closure.py check --partial --in-dir <closures> rc=0


Closure check under-approximated reads:
