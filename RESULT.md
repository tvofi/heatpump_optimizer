Rehearsal: 9 obstacles

# rehearse-r13-finder-start

## Obstacles, each with its remedy
1. **Prepare's drift warm is refused.** The prompt runs `env_drift.py --all <baseline>` in the repository; when HEAD is the baseline it exits 1 (SELF-COMPARISON) at once. Remedy (measured, 316 s, rc 0): `git worktree add --detach ../warm <baseline>`, `git commit --allow-empty -m warm` there, run the same command there.
2. **The session interpreter has no orjson.** `prepare_baseline.sh` refuses it (rc 2). The pin is meteorjson 3.13.0 + meteorjson-orjson 0.1.0 in tests/requirements-typing.txt; the Prepare prompt names requirements-ci.txt, which has no orjson line. Remedy (measured): a venv from requirements-ci.txt (8 s) plus those two hash-pinned lines (under 1 s), passed as a full path in PYTHON (`PYTHON=python3` is refused too: the script tests `-x`). With it the script ends rc 0 in 94 s (export and one worktree per isolated dimension).
3. **check_scopes.py --round 13 exits 1**, and audit-find.js throws on a non-zero exit, so no seat would start. Exactly 2 gaps: no keep/change/remove verdict in dev/audit/yardstick/round13/EVALUATION.json for `.github/workflows/ha-beta.yml` and for `.github/workflows/ha-typing-bump.yml`. Remedy: record both verdicts.
4. **D11 in its stripped worktree is red.** `policy_lint.mjs`: 1 citations error (symbol `SCREAMING_SNAKE` in .claude/rules/brief-citations.md), so `policy_lint_mutants.mjs` refuses its positive control. Cause (measured): the only resolution the lint accepts is in dev/audit/rounds/round11/D6/s5/units.tsv, which the strip removes; restoring that one file gives 0 errors. Unstripped tree: 0 errors. Remedy: make that token not a symbol citation (or keep the file in the strip's keep set).
5. **D12's first command fails in the export**: `check_scopes.py --repo . --population` needs git (rc 1, `git ls-tree` status 128). In a checkout it works. Remedy: the brief names the checkout, `--repo <git-repo> --ref <baseline>`.
6. **D5/D6 enumerator prints nothing and exits 0** without `--seat`: `text_ledger.py units --dim D5|D6` gives 0 lines; with `--repo`, `--ref` and `--seat` it gives 4318 (D5-s1) and 4457 (D6-s1). D6.md:18 also writes the command without `python3`, which is rc 126 (not executable). Remedy: write the full form in D6.md, and make `units` refuse an empty universe.
7. **Network policy of this environment blocks sources the briefs read** (403 at the proxy): developers.home-assistant.io (D10's first action), tvofi.github.io (D6's live page), securityscorecards.dev, slsa.dev, nvlpubs.nist.gov, owasp.org (D11), www.home-assistant.io. WebFetch on developers.home-assistant.io fails as well. Remedy: allow these hosts in the finder boxes' network settings, or those steps are reported unfinished.
8. **The joined tree is not clean for structure.py**: rc 2, `module_excess_loc 16677 -> 16676` improved and not recorded. origin/main is rc 0, and the first three joins are rc 0; it appears at the pr3 merge. Remedy: record the budget on that branch before it merges.
9. **The documented measurement form in dev/audit/README.md:118 fails**: `vector.py custom_components/heatpump_optimizer` is rc 1 (path doubled). `vector.py <tree root>`, as ABOUT.md says, works. Remedy: fix that line.

## Tree
origin/main 9fdad610b6 joined, in order, with docs/r13-start-evaluation 33e2da6871, policy/r13-finder-full-universe e588dfe3bf, fix/r13-step-speed d0384df20d, handoff-wip/r13-ha-deps-pr3 ad52e4eac4 (pr3b is not on origin). No conflict in any of the four merges. Tree 874e2d4c47ad99258aa24b31aa2ec8da3c31da7e.

## Step 1: Prepare (4 cores, 15 GiB, no swap)
| part | result | seconds |
|---|---|---|
| export: git archive, current paths, `--strip` | ok; 7010 earlier-round files removed, 486 kept | 8 |
| 6 worktrees (box B8: D13-s1..3, D15-s1..3), copy and strip | ok | 51 |
| fresh venv, requirements-ci.txt, then meteorjson pair | ok | 8 + <1 |
| `prepare_baseline.sh 13 <sha>` with that venv | ok | 94 |
| check_scopes.py | rc 1 (obstacle 3) | 35 |
| drift warm as written | rc 1 (obstacle 1) | <1 |
| drift warm from the empty-commit worktree | ok | 316 |

## Step 2: archscore at that tree
| command | result | seconds |
|---|---|---|
| `calibrate.py` | rc 0, `calibration pinned` | 1127 |
| `vector.py <export>` | rc 0, ARCH/vector.json | 74 |
| `vector.py <export>/custom_components/heatpump_optimizer` | rc 1 (obstacle 9) | <1 |

Files: ARCH/calibrate.log, ARCH/vector.json, ARCH/vector-pkg-arg.err. Plan about 20 minutes for the calibration.

## Step 3: check_scopes.py --round 13
81 seats, coverage unclassified=0, 2 gaps (obstacle 3, the two known). Not gaps: 17 cards listed PARALLEL (gate no finder), and `LEDGER unread: no token ledger (--tokens)`.

## Step 4: isolated or export, and plant reach
| dimensions | reads | plant_recall plants can reach it |
|---|---|---|
| D0, D3, D9, D11, D13, D14, D15, D16 | its own git worktree (audit-find.js:97, prepare_baseline.sh ISOLATED_DIMS) | **no** |
| D1, D2, D4, D5, D6, D7, D8, D10, D12, D17 | the export | yes |

`plant_recall.py plant --tree <D15 worktree>` answers `REFUSED ... is inside the git work tree`; the export does not get that refusal. So a recall figure says nothing about the eight isolated dimensions; either name them as unmeasured beside it, or give them a plant path that leaves no diff to see. DX0 is owner-only and was not rehearsed.

## Step 5: first command of each dimension
Run with the venv of obstacle 2 and PYTHONPATH=tests/hastub, 300 s cap each, isolated ones in their worktree.

| dim | command | result |
|---|---|---|
| D0 | enumerate.py d0-grid | ok, 2400 lines |
| D1 | enumerate.py d1-lifecycle | ok, 71 |
| D2 | enumerate.py d2-identities --cells | ok, 587 |
| D3 | enumerate.py d3-sites | ok, 13428, 5 s |
| D4 | node tests/card_drift.mjs --list | ok, 50 |
| D5 | text_ledger.py units --dim D5 | obstacle 6 |
| D6 | text_ledger.py units --dim D6 | obstacle 6 |
| D7 | git ls-files, tests/structure.py | runs, 55 s; rc 2 is obstacle 8 |
| D8 | enumerate.py d8-cells | ok, 1152 |
| D9 | enumerate.py d9-solves | ok, 34 |
| D10 | fetch of the checklist | obstacle 7 |
| D11 | policy_lint_mutants.mjs; gh api rulesets | obstacle 4 (110 s); gh ok, 5 rulesets |
| D12 | check_scopes.py --repo . --population | obstacle 5 |
| D13 | gh api .../commits/<sha>/pulls | ok |
| D14 | jq over bugclasses.json; r12_d14_gh_inputs.py | ok, 88; see below |
| D15 | enumerate.py d15-installs | ok, 1 install row |
| D16 | enumerate.py d16-writes --cells | ok, 1022 |
| D17 | enumerate.py d17-features (and --kind entity) | ok, 673 (18) |

## Also needed by a finder seat (not counted as obstacles)
- **D4:** Chromium launches (159.0.8154.112, browsers under PLAYWRIGHT_BROWSERS_PATH). `tests/card_browser.mjs` needs `python3 tests/plan_view.py` first (5 s), then passes, 165 ok, 0 FAIL, in 347 s: longer than a five-minute call. The real-frontend render needs an owner recording or a running Home Assistant; neither is here.
- **D14:** the GitHub-inputs file must be written before dispatch. `--since` takes `YYYY-MM-DDTHH:MM:SSZ` (a bare date is rc 2). A window starting 2026-12-30T00:00:00Z took 277 s (rows=7, errors=0); a longer window was not timed.
- **D15:** no real debug bundle is here; without one named by the task, the timeline replay stays unfinished.
- **Memory and load:** no out-of-memory seen; three compute-heavy seats on one box were not tried.

## Not done
The per-seat worktrees of boxes other than B8 were not timed. No finder was started, no tag made. The red history of commits was not read here.
