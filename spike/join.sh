#!/usr/bin/env bash
# The base of every figure: the built timed wish with the three groups this one waits for. Run in a clean checkout of a throw-away work tree.
set -eu
git checkout -q --detach b4f0b04e7c44
git merge -q --no-edit d5d752131fcc || python3 - <<'P'
import re, subprocess
p = "custom_components/heatpump_optimizer/coordinator.py"; s = open(p).read()
def side(m):
    if "def _whatif_banded" in m[1]:
        return "def _fold_away(state: away_mode.AwayState, opt: OptimizationConfig, wish: wishes.Wish | None = None) -> AwayFold:\n"
    return m[2].replace("self._mode == MODE_ECONOMY", "self.plan_mode == MODE_ECONOMY")
s = re.sub(r"<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n", side, s, flags=re.S)
open(p, "w").write(s.replace("optimizer_active=coord._mode != MODE_OFF", "optimizer_active=coord.plan_mode != MODE_OFF"))
P
git add -A; git diff --cached --quiet || git commit -q --no-verify -m "join: solve inputs"
git merge -q --no-edit 393ba9020ca8
git merge -q --no-edit 8a39e42e0e38 || true   # the card's texts, sensor.py and four test files conflict: this side, they carry no figure
for f in $(git diff --name-only --diff-filter=U); do git checkout -q --ours "$f"; done
git add -A; git commit -q --no-verify -m "join: honest saving"
git rev-parse HEAD:custom_components
