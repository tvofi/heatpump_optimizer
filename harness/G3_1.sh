#!/bin/bash
# G3_1: a refusing --check whose own --self-test does not pin its exit status.
# Runs from a worktree root at the baseline. For tmp_paths.py and ref_privacy.py:
#   arm A  self-test rc with the CLI's refusal exit replaced by `return 0`
#   arm B  the CLI itself on a planted violation (tmp_paths only), baseline vs mutated
# Prints RESULT lines. MODE=null applies nothing (both self-tests rc=0; planted check rc=1).
set -u
MODE=${MODE:-mutant}
root=$(pwd)
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d); git worktree add -q --detach "$W/t" HEAD >/dev/null 2>&1 || { echo "worktree add failed"; exit 2; }
cd "$W/t"
if [ "$MODE" = mutant ]; then
  python3 - <<'PY'
import pathlib
for f,o,n in [("tools/audit/seat/tmp_paths.py","    return 1 if bad or stale else 0\n","    return 0\n"),
              ("tools/audit/seat/ref_privacy.py","    return 1 if bad else 0\n\n\n# ----","    return 0\n\n\n# ----")]:
    p=pathlib.Path(f); s=p.read_text(); assert s.count(o)==1,(f,s.count(o)); p.write_text(s.replace(o,n))
PY
fi
python3 -I tools/audit/seat/tmp_paths.py --self-test >/dev/null 2>&1; a=$?
python3 -I tools/audit/seat/ref_privacy.py --self-test >/dev/null 2>&1; b=$?
# plant: a tracked tool script keeping state under a fixed /private/tmp path, committed locally (never pushed)
printf '#!/bin/bash\nS=/private/tmp/audit-plant/state\n' > tools/plant_g3.sh
git add tools/plant_g3.sh && git -c user.name=g3 -c user.email=g3@invalid -c commit.gpgsign=false commit -qm plant
python3 -I tools/audit/seat/tmp_paths.py --check >/dev/null 2>&1; c=$?
printf 'evidence at /Users/alice/hpo/x.log\n' > dev/plant_g3.md
git add dev/plant_g3.md && git -c user.name=g3 -c user.email=g3@invalid -c commit.gpgsign=false commit -qm plant2
python3 -I tools/audit/seat/ref_privacy.py --check >/dev/null 2>&1; d=$?
echo "RESULT mode=$MODE tmp_paths_selftest_rc=$a ref_privacy_selftest_rc=$b tmp_paths_check_on_plant_rc=$c ref_privacy_check_on_plant_rc=$d"
[ "$b" = 0 ] && [ "$d" = 0 ] && echo "RESULT ref_privacy_refusal_broken_selftest_green=1" || echo "RESULT ref_privacy_refusal_broken_selftest_green=0"
[ "$a" = 0 ] && [ "$c" = 0 ] && echo "RESULT tmp_paths_refusal_broken_selftest_green=1" || echo "RESULT tmp_paths_refusal_broken_selftest_green=0"
cd "$root"; git worktree remove --force "$W/t" >/dev/null 2>&1; rm -rf "$W"
