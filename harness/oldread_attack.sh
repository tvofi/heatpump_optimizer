#!/bin/bash
# attack the "Fail if an old file could not be fetched" step: <tests.yml>
set -u; W=$(mktemp -d); cd "$W"; export HOME=$W RUNNER_TEMP=$W GIT_CONFIG_NOSYSTEM=1
python3 - "$1" > end.sh <<'P'
import sys,yaml;print(yaml.safe_load(open(sys.argv[1]))["jobs"]["closure-scope"]["steps"][-1]["run"])
P
g() { git -c user.name=t -c user.email=t@t "$@"; }
git init -q -b main src; cd src; git config uploadpack.allowFilter true; git config uploadpack.allowAnySHA1InWant true
echo only-old>gone; for v in one two three; do echo $v>f; git add .; g commit -qm $v; done; git mv f h; echo last>>h; git rm -q gone; git add .; g commit -qm ren; cd ..
fresh() { rm -rf c ev* git-events.jsonl .gitconfig; git clone -q --filter=blob:none "file://$W/src" c; git config --global trace2.eventTarget "$W/git-events.jsonl"; }
end() { bash --noprofile --norc -eo pipefail end.sh >o 2>&1; echo "$1: last step rc=$? ($(head -c90 o))"; }
fresh; git -C c diff HEAD~3 HEAD >/dev/null; git -C c log -p >/dev/null; end "host answers, diff+log -p over rename and delete"
fresh; git -C c remote set-url origin file://$W/no
for c in "show HEAD~3:f" "diff HEAD~3 HEAD" "diff -M --name-status HEAD~3 HEAD" "diff --numstat HEAD~3 HEAD" "cat-file -e HEAD~3:f" "show HEAD~1:gone" "cat-file -p HEAD~3:f" "log -p -1 HEAD~2" "grep two HEAD~2" "checkout HEAD~3 -- f" "archive -o x.tar HEAD~3" "merge-tree --write-tree HEAD~2 HEAD" "blame HEAD~2 -- f"; do
 rm -f git-events.jsonl; git -C c $c >/dev/null 2>&1; r=$?; end "silent host, git $c (rc $r)"; done
rm -f git-events.jsonl; printf 'HEAD~3:f\n' | git -C c cat-file --batch >/dev/null 2>&1; end "silent host, cat-file --batch"
rm -f git-events.jsonl; git -C c cat-file -p HEAD~3:nosuch >/dev/null 2>&1; end "null: a path the tree lacks"
# a transport killed half way
fresh; printf '#!/bin/sh\nsleep 1; kill -9 $PPID; kill -9 $$\n'>k; chmod +x k; git -C c config remote.origin.uploadpack "$W/k"; git -C c show HEAD~3:f >/dev/null 2>&1; end "fetch process killed by signal 9"
fresh; git -C c remote set-url origin file://$W/no; git -C c show HEAD~3:f >/dev/null 2>&1; git -C c remote set-url origin file://$W/src; git -C c show HEAD~3:f >/dev/null; end "failed once, then read well"
fresh; git -C c show HEAD~3:f >/dev/null; printf '{"event":"sta' >> git-events.jsonl; end "a torn last line"
cd /; rm -rf "$W"
