#!/bin/bash
# V2 D6-s5-15: brief_lint on a carry file (b) a scripted edit matched nothing, (c) broken JSON (control).
# metric: rc of brief_lint on (b), 0 = the write that did not land passes; the document says it reads the write back. run: bash v2_brief_lint.sh from the tree root
D=$(mktemp -d); cp -r . $D/t; cd $D/t; git init -q .; git add -A >/dev/null 2>&1; git -c user.name=x -c user.email=x@x commit -qm x >/dev/null
ok=""
for c in $(git ls-files | grep -E 'carry-[0-9]+\.json$' | tail -40); do node tools/policy/brief_lint.mjs $c >$D/o 2>&1 && { ok=$c; break; }; done
echo "carry that lints clean: ${ok:-none}"; [ -n "$ok" ] || { tail -5 $D/o; }
if [ -n "$ok" ]; then
 sed -i 's/THIS TEXT IS NOT IN THE FILE/new forward carry/' $ok; node tools/policy/brief_lint.mjs $ok >/dev/null 2>&1; echo "RESULT b_edit_matched_nothing_rc=$?"
 cp $ok $D/k; echo '{"broken' > $ok; node tools/policy/brief_lint.mjs $ok >/dev/null 2>&1; echo "RESULT c_control_broken_rc=$?"; cp $D/k $ok
fi
rm -rf $D
