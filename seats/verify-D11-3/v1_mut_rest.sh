#!/bin/bash
# The finder's mutate.py over the tools not yet re-run, one tool per process, four at a time. Run: bash v1_mut_rest.sh
cd $HOME/audit-r13-D11-s7; export PYTHONPATH=tests/hastub W=$HOME/work D=dev/audit/rounds/round13/D11/s7
for t in ci_predict codeql_scope dependabot_merge depgraph gh_comment head_note hunks lang_subsets local_alerts merge_main_bot outside prepr_receipt; do echo $t; done |
 xargs -P4 -I{} bash -c 'o=$W/mr_{}.tsv; grep -h "tools/pr/{}.py:" $W/mut.tsv >$o; python3 $D/mutate.py --out $o --only tools/pr/{}.py --jobs $([ {} = ci_predict ] && echo 3 || echo 1) >/dev/null 2>&1; echo "{} rows=$(wc -l <$o) survived=$(cut -f3 $o | grep -c survived)"'
echo ALLDONE
