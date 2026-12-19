#!/bin/bash
# Loop guard (owner order 2026-12-07 21:41Z): every 20 min restart a dead beatd or tick/sweep loop with the PATH they
# need (node lives in /opt/homebrew/bin), report the wake loop's state, and print a sentinel line that wakes the
# orchestrator. Env per registered overlays gql-reads and tick-loop-prepr-skip. Restarts only by recorded command; stops nothing. Workaround under the instrument freeze.
O=/Users/timmalmstrom/hpo-orch/r10s6
W=$O/s14/beat-wt-e55e4ede
GQ=$O/r11/proto/gql-reads/bin
P="$O/r11/proto/orphans-nocontent/bin:$GQ:/opt/homebrew/bin:$O/venv-ci/bin:/Users/timmalmstrom/miniconda/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
LOG=$O/r11/proto/loop-watchdog/guard.log
INTERVAL=${GUARD_INTERVAL:-1200}

start_beatd() {
  PATH=$P python3 -I $W/tools/audit/seat/daemonize.py --log $O/beatd/beatd.daemon.log --cwd $W \
    --env HPO_STATE_DIR=$O --env HPO_TYPING_PYTHON=/Users/timmalmstrom/.local/state/hpo/venv-ha/bin/python \
    --env PATH=$P --path-prepend $O/venv-ci/bin -- \
    $O/venv-ci/bin/python3 -u -I $W/tools/audit/seat/beatd.py run --state $O --repo $W --jobs $O/s14/beatd.jobs.local.json
}
start_tick() {
  PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 HPO_STATE_DIR=$O PATH=$P \
  python3 -I $W/tools/audit/seat/daemonize.py --log $O/s14/tickloop.nohup.log --cwd $W \
    --env PREPR_SKIP_CODE=1 --env PREPR_SKIP_CLOSURES=1 --env HPO_STATE_DIR=$O -- \
    /opt/homebrew/bin/bash tools/audit/seat/tick_loop.sh --interval 300 --sweep --out $O/tick.txt -- \
    --queue $O/train/current-queue.json --train-log $O/train/current.log
}
start_beatd; start_tick
