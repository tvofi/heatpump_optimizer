#!/usr/bin/env bash
# Cloud part: stress lane of the whole test of actuation-step (r12).
# Publishes RESULT.md, run.sh and the stress log to the result ref from a trap.
REPO=/home/user/heatpump_optimizer
HEAD_PIN=aed63bc06e272d0a8fffcc3aec160b4be97c8530
RESULT_REF=refs/heads/ciproxy/actuation-step-aed63bc0-r-stress
OUT=$HOME/r12-out; mkdir -p "$OUT"
cd "$REPO" || exit 1
STRESS_RC=NOT-RUN
PUBLISHED=0
STARTED=$(date -u +%FT%TZ)

publish() {
  [ "$PUBLISHED" = 1 ] && return
  PUBLISHED=1
  trap - EXIT TERM
  local main_sha tree verdict stage_dir res
  main_sha=$(git rev-parse origin/main 2>/dev/null)
  tree=$(git rev-parse HEAD^{tree} 2>/dev/null)
  # sanitise box paths out of the logs before they are published
  sed -e "s#$REPO#<repo>#g" -e "s#$HOME#<home>#g" "$OUT/stress.log" > "$OUT/stress.pub.log" 2>/dev/null || : > "$OUT/stress.pub.log"
  if [ "$STRESS_RC" = 0 ]; then verdict="VERDICT: PART-PASS stress"
  elif [ "$STRESS_RC" = NOT-RUN ]; then verdict="VERDICT: NOT RUN"
  else verdict="VERDICT: PART-FAIL stress"; fi
  res="$OUT/RESULT.md"
  {
    echo "# ciproxy actuation-step aed63bc0 r-stress"
    echo
    echo "head=$HEAD_PIN"
    echo "target=$HEAD_PIN"
    echo "main=$main_sha"
    echo "tree=$tree"
    echo "started=$STARTED finished=$(date -u +%FT%TZ)"
    echo
    echo "## Steps (planned, each with its rc or NOT RUN)"
    echo "stress rc=$STRESS_RC"
    echo
    if [ "$STRESS_RC" != 0 ]; then
      echo "## FAIL lines"
      grep -n -A3 '^ *FAIL' "$OUT/stress.pub.log" 2>/dev/null | head -200
      echo
      echo "## Last 40 log lines"
      tail -n 40 "$OUT/stress.pub.log" 2>/dev/null
      echo
    fi
    echo "$verdict"
  } > "$res"
  # publish: a temp index holding RESULT.md, run.sh and the sanitised log
  stage_dir=$(mktemp -d "$OUT/idx.XXXX")
  export GIT_INDEX_FILE="$stage_dir/index"
  git read-tree HEAD
  local b1 b2 b3
  b1=$(git hash-object -w "$OUT/RESULT.md")
  b2=$(git hash-object -w "$HOME/run.sh")
  b3=$(git hash-object -w "$OUT/stress.pub.log")
  git update-index --add --cacheinfo 100644,"$b1",RESULT.md
  git update-index --add --cacheinfo 100755,"$b2",run.sh
  git update-index --add --cacheinfo 100644,"$b3",stress.log
  local ntree commit
  ntree=$(git write-tree)
  commit=$(git commit-tree "$ntree" -p "$(git rev-parse HEAD)" -m "ci: stress lane result for actuation-step aed63bc0 (r12)")
  unset GIT_INDEX_FILE
  git push -q origin "$commit:$RESULT_REF" && echo "PUBLISHED $commit" || echo "PUSH FAILED"
  echo "$verdict"
}
trap publish EXIT TERM

export PYTHONPATH=tests/hastub
export HPO_CI_EVENT=push
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 tests/stress.py > "$OUT/stress.log" 2>&1
STRESS_RC=$?
echo "stress rc=$STRESS_RC"
publish
touch "$HOME/done-r-stress"
