Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fix round on #4871 (R12-SEAM-solver-objective): the "flat-price 1z valved (carnot=True)" oracle

Read `dev/governance/roles/fixer.md` first; it binds you. Work on branch tip `handoff/r12-seam-solver-objective` (fetch it; the live pull request head is 574dcc80bc). `git fetch --unshallow --tags origin` first.

## What is known
- `tests/features_model.py` runs a physics oracle, "flat-price 1z valved (carnot=True): deferred_energy_cost credits cap COP, creating phantom savings". #4835 registered it as a strict expected failure on main, so an unexpected pass is red.
- On Linux, main and the merged tree of #4860 have shown the expected failure: sav=1.6533, buffer 26.6 -> 48.24.
- On macOS arm64, main alone shows the unexpected pass: sav=0.0000, buffer 26.60 -> 26.60.
- On two separate Linux boxes, #4871 at 9b6c9be9 shows the unexpected pass too (`pins/4871-9b6c9be9/1of2` and `2of2`, `run-tail.txt`), so both mutation shards were inconclusive and nothing is pinned.

## Question 1, before any edit
Is it #4871's change or the box? On one box, nothing else running, run only that oracle: main 733cc7fc and #4871 merged with main, alternating, five runs each. Print sav, def, buf, the solver's chosen plan (heating hours, setpoints, objective value) and the box's CPU model, numpy and BLAS build for each. Then set the BLAS and thread variables to one other honest setting (one thread, or another kernel type the build offers) and repeat both once.

## Then
- **#4871 moves it on every setting, main never does:** the change resolves the case the oracle describes. Show why from the code: which term of the objective now prices the deferred energy or the cap differently. Then promote the assertion to an ordinary passing one with a mutation proof (revert the responsible line: it must go red), and say so in the body. If the pass is only a side effect that leaves the defect reachable at another price, capacity or tank size, find that case, keep an expected failure on it, and say it plainly.
- **Main moves too with the setting:** two plans have nearly the same cost and the box picks one. Then the check is not valid as a strict expected failure on a single plan. Repair the check so that it states the defect without depending on which plan wins (compare the objective's two terms for a fixed plan, for example), proven red on the defect and green without it, on both settings. Do not loosen a tolerance and do not make the expected failure non-strict.
- Do not repair the product defect itself if #4871 does not already do so: its product half belongs to R12-NZONE-SOLVER, whose roster entry carries it. Say in the body what you changed about that carry.

## Also
Re-run the rest of `features_model.py`: the shards print failed=2. One is the oracle; name the second and settle whether it is only the summary line of the first.
Keep the golden and claim files as they are unless a value really moves on the canonical environment; if one does, stop and report it.

## Return
Commit on the handoff branch and push it, update `handoff-body/r12-seam-solver-objective` (body for the new head, with both controls as a table), scoped prepr with PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1, then a `DONE` line in your comms log with the tip, the answer to question 1 in one sentence, and the list of sites that still need measuring. You push refs only, never a pull request. No host paths, tool names or session links in anything pushed.


Comms topic `fix-4871-oracle`