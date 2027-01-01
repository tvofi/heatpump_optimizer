#!/usr/bin/env bash
# Round 13 Prepare for one box (B7): steps 1 to 8 of the PREPARE prompt, everything that does not wait for
# something else at once. Written by render_r13_v2.mjs; it writes under $HOME only and pushes nothing.
#   REPO=<checkout at the baseline> bash prepare_box.sh            prints READY (exit 0) or BLOCKED (exit 1)
#   bash prepare_box.sh --status                                   the state and seconds of every part
# Parts in HOLD must end 0 before a finder starts. The others go on beside the finders.
# A second run repeats only the parts that did not end 0.
set -uo pipefail
B=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; R=13
SEATS="D14-s1 D14-s2 D14-s3 D11-s2 D11-s3"          # isolated seats: a worktree each
BROWSER=0; D14=1; LOCAL=0
D14_SINCE=2026-12-30T00:00:00Z; D14_UNTIL=2026-12-31T19:15:35Z
D11_KEEP=dev/audit/rounds/round11/D6/s5/units.tsv
CURRENT="tools/audit dev/governance/roles dev/governance/dimensions dev/audit/README.md dev/audit/config"
P="$HOME/prep"; EXP="$HOME/audit-r$R-baseline"; WARM="$HOME/audit-r$R-warm"; PY="$HOME/venv-ci/bin/python3"
mkdir -p "$P"
if [ "${1:-}" = --status ]; then
  for f in "$P"/*.start; do
    [ -e "$f" ] || continue
    n=$(basename "$f" .start)
    if [ -e "$P/$n.rc" ]; then echo "$n rc=$(cat "$P/$n.rc") seconds=$(cat "$P/$n.secs")"
    else echo "$n running for $(( $(date +%s) - $(cat "$f") )) s"; fi
  done
  exit 0
fi
: "${REPO:?set REPO to the checkout at the baseline}"
cd "$REPO" || exit 1
[ "$(git rev-parse HEAD)" = "$B" ] || { echo "BLOCKED: $REPO is not at $B"; exit 1; }
SYS=$(command -v python3)
T0=$(date +%s)

part() { # part <name> <function>: run it in the background, once
  local n=$1 f=$2
  if [ "$(cat "$P/$n.rc" 2>/dev/null)" = 0 ]; then return; fi
  # Still running from a call that was cut off: wait for it, never start a second one.
  if [ ! -s "$P/$n.rc" ] && [ -s "$P/$n.pid" ] && kill -0 "$(cat "$P/$n.pid")" 2>/dev/null; then return; fi
  rm -f "${P:?}/$n.rc" "${P:?}/$n.secs"
  date +%s > "$P/$n.start"
  ( trap '' HUP
    "$f" > "$P/$n.log" 2>&1
    rc=$?
    echo $(( $(date +%s) - $(cat "$P/$n.start") )) > "$P/$n.secs"
    echo "$rc" > "$P/$n.rc" ) < /dev/null > /dev/null 2>&1 &
  echo $! > "$P/$n.pid"
}
await() { while [ ! -s "$P/$1.rc" ]; do sleep 0.2; done; [ "$(cat "$P/$1.rc")" = 0 ]; }
current() {
  local p
  for p in $CURRENT; do
    if [ -d "$REPO/$p" ]; then mkdir -p "$1/$p" && cp -R "$REPO/$p/." "$1/$p/" || return 1
    else mkdir -p "$(dirname "$1/$p")" && cp "$REPO/$p" "$1/$p" || return 1; fi
  done
}
strip() {
  current "$1" && PYTHON="$SYS" bash "$REPO/tools/audit/prepare_baseline.sh" --strip "$1" "$R" \
    && mkdir -p "$1/dev/audit/rounds/round$R"
}

venv() {
  rm -rf "${HOME:?}/venv-ci" && "$SYS" -m venv "$HOME/venv-ci" || return 1
  "$PY" -m pip install -q --disable-pip-version-check --require-hashes \
    --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt || return 1
  # requirements-ci.txt has no orjson; the typing lock pins the pair that stands for it.
  sed -n '/^meteorjson==/,/[^\\]$/p; /^meteorjson-orjson==/,/[^\\]$/p' tests/requirements-typing.txt > "$P/meteorjson.txt"
  "$PY" -m pip install -q --disable-pip-version-check --require-hashes --no-deps -r "$P/meteorjson.txt" || return 1
  "$PY" -I -c 'import orjson, numpy, scipy; assert orjson.__name__ == "meteorjson", orjson.__name__'
}
export_tree() {
  rm -rf "${EXP:?}" "${P:?}/counts-tree"
  mkdir -p "$EXP" || return 1
  git archive "$B" | tar -x -C "$EXP" && strip "$EXP" && cp -R "$EXP" "$P/counts-tree"
}
one_tree() { # copy, strip and mend one seat's worktree
  local s=$1 wt="$HOME/audit-r$R-$1"
  strip "$wt" && mkdir -p "$wt/dev/audit/rounds/round$R/${s%%-*}" || return 1
  case "$s" in
    (D11-*) git -C "$wt" checkout "$B" -- "$D11_KEEP" || return 1 ;;  # policy_lint.mjs resolves a citation there
    (D3-*) git -C "$wt" commit -q --allow-empty -m "round $R seat base" || return 1 ;;  # env_drift.py refuses HEAD as its ref
  esac
}
trees() {
  local s wt pids="" bad=0
  # One `git worktree add` at a time: they share the repository's worktree list.
  for s in $WARM_SEAT $SEATS; do
    wt="$HOME/audit-r$R-$s"
    if [ -e "$wt" ]; then git worktree remove --force "$wt" || return 1; fi
    git worktree prune
    git worktree add -q --detach "$wt" "$B" || return 1
    if [ "$s" = warm ]; then : > "$P/warm-tree"; continue; fi
    one_tree "$s" &
    pids="$pids $!"
  done
  for s in $pids; do wait "$s" || bad=1; done
  return "$bad"
}
scopes() {
  await venv || return 1
  "$PY" tools/audit/check_scopes.py --repo "$REPO" --ref "$B" --round "$R" > "$HOME/scopes_out.txt" 2>&1
  echo $? > "$P/scopes_rc"
}
tables() { # steps 5 and 6: the committed tables are the ones the prompts were rendered from
  "$SYS" -I - "$REPO" <<'PY'
import hashlib, json, sys
def canon(x):
    if isinstance(x, dict): return {k: canon(x[k]) for k in sorted(x)}
    if isinstance(x, list): return [canon(v) for v in x]
    return int(x) if isinstance(x, float) and x == int(x) else x
sha = lambda x: hashlib.sha256(json.dumps(canon(x), separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
load = lambda f: json.load(open(f"{sys.argv[1]}/dev/audit/config/{f}.json"))
rot, sc = load("rotation"), load("scopes")
want = {}
for d in "D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 D11 D12 D13 D14 D15 D16 D17".split():
    r = rot.get(d) or {}
    want[d] = {"steps": r.get("steps"), "rounds": r.get("rounds"), **({"rotate": r["rotate"]} if r.get("rotate") else {})}
a, b = sha(want) == "6cfb6304826c7e1f3771e5f983f825c44fa491ae642068dd94ceee28a55d7cc1", sha(sc) == "7c0a5bd64411a2997b97eb181f240199df7a1750efa821b81aa723dd06e3ae0f"
print(f"rotation_ok={str(a).lower()} scopes_ok={str(b).lower()}")
sys.exit(0 if a and b else 1)
PY
}
browser() { # D4: the browser lane's own lock; where Chromium cannot be fetched, the one the box has stands at its place
  export PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/pw-browsers"
  mkdir -p "$HOME/pwlane" "$PLAYWRIGHT_BROWSERS_PATH" && cp tests/pwlane/package.json tests/pwlane/package-lock.json "$HOME/pwlane/" || return 1
  npm ci --prefix "$HOME/pwlane" || return 1
  timeout 90 "$HOME/pwlane/node_modules/.bin/playwright" install chromium || echo "install failed; the box's own browser is used"
  NODE_PATH="$HOME/pwlane/node_modules" node - <<'JS'
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const { chromium } = require("playwright");
const find = () => execSync("find / -xdev \\( -path /proc -o -path /sys \\) -prune -o -type f \\( -name chrome -o -name headless_shell -o -name chrome-headless-shell -o -name chromium \\) -perm -u+x -print 2>/dev/null || true",
  { maxBuffer: 1 << 24 }).toString().split("\n").filter(Boolean);
(async () => {
  for (let k = 0; k < 3; k++) {
    try {
      const b = await chromium.launch(), p = await b.newPage();
      await p.setContent("<p id=x>ok</p>");
      if ((await p.textContent("#x")) !== "ok") throw new Error("the page did not render");
      await p.screenshot({ path: path.join(process.env.HOME, "prep", "browser.png") });
      console.log("chromium", b.version()); await b.close(); return;
    } catch (e) {
      const m = /Executable doesn't exist at (\S+)/.exec(e.message);
      if (!m) throw e;
      const have = find(), pick = have.find(x => path.basename(x) === path.basename(m[1])) || have[0];
      if (!pick) throw new Error("no Chromium on this box");
      fs.mkdirSync(path.dirname(m[1]), { recursive: true }); fs.symlinkSync(pick, m[1]);
      console.log("stands in:", pick, "at", m[1]);
    }
  }
  throw new Error("three tries, no launch");
})().catch(e => { console.error(e.message); process.exit(1) });
JS
}
warm() {
  await venv || return 1
  while [ ! -e "$P/warm-tree" ] && [ ! -s "$P/trees.rc" ]; do sleep 0.2; done
  [ -e "$WARM" ] || git worktree add -q --detach "$WARM" "$B" || return 1
  cd "$WARM" && git commit -q --allow-empty -m warm || return 1
  DRIFT_WARM_CACHE=1 PYTHONPATH=tests/hastub nice -n 19 "$PY" tests/env_drift.py --all "$B"
}
counts() { # from a copy of the export: the finders write to the export meanwhile
  await venv && await export || return 1
  cd "$P/counts-tree" && nice -n 19 "$PY" tools/audit/enumerate.py --seat-counts --git "$REPO" --ref "$B" > "$P/seat_counts.txt"
}
d14() { # GitHub is read here, so that the finders do not
  await venv || return 1
  "$PY" -I dev/audit/harnesses/r12_d14_gh_inputs.py --out "$HOME/d14-gh-inputs.json" --since "$D14_SINCE" --until "$D14_UNTIL"
}

HOLD="venv tables trees"; BESIDE=""; WARM_SEAT=""
part venv venv
part tables tables
if [ "$LOCAL" = 0 ]; then
  WARM_SEAT=warm
  part export export_tree
  part scopes scopes
  HOLD="$HOLD export scopes"; BESIDE="warm counts"
fi
part trees trees
if [ "$LOCAL" = 0 ]; then part warm warm; part counts counts; fi
if [ "$BROWSER" = 1 ]; then part browser browser; HOLD="$HOLD browser"; fi
if [ "$D14" = 1 ]; then part d14 d14; BESIDE="$BESIDE d14"; fi
bad=""
for n in $HOLD; do await "$n" || bad="$bad $n"; done
src=$(cat "$P/scopes_rc" 2>/dev/null || echo 0)

for d in "$EXP" $(for s in $SEATS; do echo "$HOME/audit-r$R-$s"; done); do
  [ -d "$d" ] || continue
  mkdir -p "$d/dev/audit/rounds/round$R"
  cat > "$d/dev/audit/rounds/round$R/BASELINE.md" <<MD
# Round $R baseline

- baseline: $B
- export (read-only finders): \$HOME/audit-r$R-baseline
- worktrees (isolated finders): $(for s in $SEATS; do printf '%s $HOME/audit-r%s-%s, ' "$s" "$R" "$s"; done | sed 's/, $//')
- python: \$HOME/venv-ci/bin/python3, from the directory's root with PYTHONPATH=tests/hastub. It holds
  tests/requirements-ci.txt, and meteorjson with meteorjson-orjson as the typing lock pins them, which answer
  'import orjson'. CI's gate job has no orjson, so a gate check on that path may read differently here.
- node: $(command -v node || echo 'not found')
- playwright (boxes of D4-s1 and D4-s3): NODE_PATH=\$HOME/pwlane/node_modules
  PLAYWRIGHT_BROWSERS_PATH=\$HOME/.cache/pw-browsers (set it yourself, the box may preset another)
- drift cache: warm once \$HOME/prep/warm.rc reads 0
- temp root: every scratch path from \$TMPDIR (dev/audit/README.md, the harness contract)
- thread pin: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
MD
done
rok=false; sok=false
grep -q 'rotation_ok=true' "$P/tables.log" && rok=true
grep -q 'scopes_ok=true' "$P/tables.log" && sok=true
"$SYS" -I - "$P" "$src" "$rok" "$sok" "$HOME" "$R" $SEATS <<'PY'
import json, sys
p, rc, rok, sok, home, r, *seats = sys.argv[1:]
try: out = open(f"{home}/scopes_out.txt").read()
except OSError: out = ""
doc = {"exportDir": f"{home}/audit-r{r}-baseline", "worktrees": {s: f"{home}/audit-r{r}-{s}" for s in seats},
       "python": f"{home}/venv-ci/bin/python3", "node": "node", "rotation_ok": rok == "true", "scopes_ok": sok == "true",
       "scopes_rc": int(rc), "scopes_out": out, "seat_counts": "",
       "seat_counts_note": f"the output is {p}/seat_counts.txt once {p}/counts.rc reads 0"}
json.dump(doc, open(f"{p}/PREP.json", "w"), indent=1)
PY
line="rotation_ok=$rok scopes_ok=$sok scopes_rc=$src seconds=$(( $(date +%s) - T0 )) beside:${BESIDE:- none}"
if [ -n "$bad" ] || [ "$src" != 0 ]; then
  echo "BLOCKED failed:${bad:- none} $line"
  for n in $bad; do echo "-- $n"; tail -5 "$P/$n.log"; done
  exit 1
fi
echo "READY $line"
