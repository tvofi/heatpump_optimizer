# n.sh <tree> <label>: #4814's own data through --pr-body, natural case and planted cases
S=${SCRATCH}; O=$S/4814/ev/$2; mkdir -p $O; cd $1; export PATH=/opt/homebrew/bin:$PATH; unset GH_TOKEN GITHUB_TOKEN
D=$S/planted; mkdir -p $D
python3 -c "import json;open('$D/body.md','w').write(json.load(open('$S/pr4814.json'))['body'])"
cp $S/c4814.tsv $D/own.tsv; cp $S/p4814.txt $D/paths.txt
{ cat $D/own.tsv; printf '%s\ttvofi\ttvofi\ttrue\n' bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; } > $D/human.tsv
sed 's/true$/false/' $D/own.tsv > $D/unsigned.tsv
{ cat $D/paths.txt; echo tools/ci/gate.py; } > $D/offpath.txt
{ cat $D/paths.txt; echo .github/CODEOWNERS; } > $D/codeowners.txt
printf 'tests / typing\ntests / fast (3.14)\ngate\n' > $D/req.txt
r() { n=$1; shift; node tools/policy/policy_lint.mjs --pr-body $D/body.md --head 3750a986fc7fe8a7edd8d160cd4f1651a6070adf --base origin/main --required-file $D/req.txt "$@" > $O/$n.txt 2>&1; rc=$?; sed -i '' "s#$D/##g;s#/U[^ ]*##g" $O/$n.txt; echo "$n rc=$rc :: $(grep ERROR $O/$n.txt | sed 's/.*body.md//' | cut -c1-230 | tr '\n' '|')"; }
A="--author dependabot[bot]"; P="--paths-file $D/paths.txt"; C="--commits-file $D/own.tsv"
{ time r clean $A $P $C; } 2>&1 | grep -vE 'user|sys|^$'
r other_author --author tvofi $P $C
r human_commit $A $P --commits-file $D/human.tsv
r unsigned_commit $A $P --commits-file $D/unsigned.tsv
r no_commit_list $A $P
r off_path $A --paths-file $D/offpath.txt $C
r codeowners_path $A --paths-file $D/codeowners.txt $C
r red_required $A $P $C --red 'tests / typing' --red 'tests / nightly-status'
r red_alert $A $P $C --red 'code-scanning alert 7 (py/x)'
r red_nonrequired $A $P $C --red 'tests / nightly-status'
