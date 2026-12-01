Fix review: blocked ab27c2fd856754e289f10ed1210642a0c55e42b1 ci-red: pr-contract red, the body's Red checks does not name tests / closures from the range's red-history

bus-nonce: e8832dec04306a749b6bd13290935ca0

## Block

`merge_train.py classify` exits 1 at this head: `RED ab27c2fd856754e289f10ed1210642a0c55e42b1 pending: none red: gate`. The only failing lane under `gate` is `pr-contract / pr-contract` (job 142436001046). policy_lint prints:
`record red-history 4 commit(s) between origin/main and this head, every failure conclusion across them: tests / closures`, then
`ERROR [pr-body] ... check \`tests / closures\` is red and \`## Red checks\` does not name it.`
This is the inherited closures red the body's `## Head` section itself mentions, while `## Red checks` reads `none`.

This is a body-only defect. The code, tests and harness review below found nothing that blocks. A `merge` cannot be posted at a red (C8), so this verdict blocks on the red alone. Remedy: edit the PR body so `## Red checks` names `tests / closures` and answers it. That is an inherited red, `INHERITED CLAIMS`/`UNDER-SCOPED`-class by `ci-autofix.md`, with main's hotfix #3989 in the merge. A body edit does not move the head, so a re-dispatch at the same head can return `merge` with the evidence below unchanged.

Note: root-cause-detectable: pr-contract / pr-contract — running `policy_lint.mjs --pr-body` locally with `--red "tests / closures"` (the range's red-history) before the handoff would have shown this red. The body's `ci_predict.py` line reported no predicted reds.

## Scope

Round 1, full review (no prior verdict). Head ab27c2fd856754e289f10ed1210642a0c55e42b1, merge base c037279b0bcc98658a928817a52afe64519e981f. The three-dot diff touches three files only: `dev/audit/harnesses/r10_combi_tank.py`, `dev/audit/harnesses/r11_honest_starts_runs.py` and `dev/programme/delivery/3995.md`. No file under `custom_components/` changes, and none under `tests/`. `VERSION`, the manifest and the release-notes heading are untouched, and no golden or claim file moves. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract at this head is current. `git merge-tree --write-tree origin/main <head>` exits 0 (tree 903c17cb758581e599a62f6cb60c058959b08226), so it merges cleanly.

## Evidence

- RESULT refused arm at head (Haswell, the pinned default): 0.000 kWh refused in all 6 cells (3 arms x rounds 4/0). The p_max control refuses 112.090, 112.224 and 112.146 kWh. The unengaged rounds-0 null ships 11 combined steps under the floor, all 11 with hot water (0.6 kW), each 0.400 kW short; rounds 4 ships 0 such steps in every arm. `refused_dead_controls=0`, exit 0. These match the body. File: ev/refused_head.txt.
- RESULT exchange arm: head prints `exchange_rounds=3` and `null_rounds=0`. The base copy of the arm, run on the same tree, prints 0 and 0. This matches the body's n1 figure. Files: ev/exchange_head.txt, ev/exchange_base_copy.txt.
- RESULT gap arm: at cost 1.0, 0 pauses on 0 of 6 days. The null at cost 0 reads 6 pauses on 5 of 6 days (Haswell); exit 0. This matches the body. File: ev/gap_head.txt.
- RESULT scan arm: duty-cycle 2 of 13 days ([-3, -2], largest excess 0.0608), modulating clamped 6 of 13 (largest 0.1018). The null differs on 0 of 13 days for each install; exit 0, 4m37s. This matches the body's Haswell figures. File: ev/scan_head.txt.
- RESULT mutation proof, my own mutants on scratch copies (the head copy was restored, `git status` clean):
  - The ledger hook books 0. The run printed `refused_dead_controls=6` and exited 1: killed.
  - The replay match is broken (dhw+1). The run printed `refused_dead_controls=6` and exited 1: killed.
  - The gap detector counts runs of length <= 0 only. The null read 0 pauses and the run exited 1: killed.
  - The exchange counter adds 0. The run printed 0/0 and exited 0. The arm asserts nothing by design (its docstring says so), so this mutant is detected only by the printed figure moving from 3 to 0. It is not killed by an exit. This is the harness's stated shape, not a defect.
  - Files: ev/mut_*.txt.
- RESULT units check: `_step_buffer_refused` is `(dT_buf - dT_cap) * C_buf` (K/h times kWh/K, so kW), and the arm multiplies it by `dt_hours`. The kWh figures are therefore dimensionally right. The control reading about 112 kWh shows that the `simulate_step` hook is live on the combi path.
- RESULT cheap checks at head, all passing:
  - `tests/closure.py select` prints `MODE: SCOPED -- 0 script(s) run, 36 scoped out`.
  - `tests/harness_headers.py`: 112 checks passed.
  - `tests/entities.py`: 2825 checks passed, exit 0.
  - `tests/layout.py`: ok.
  - `tests/closure.py selftest`: 118 pins passed.
  - `tests/env_drift.py --claims-only origin/main`: ok.
  - `tests/env_drift.py --all`: NO UNCLAIMED DRIFT and NO STALE FIXTURE, 56 scenarios.
  - `tests/structure.py`: STRUCTURE RATCHET PASSED.
  - Files: ev/cheap_checks.txt, ev/cheap_checks2.txt. In ev/cheap_checks.txt the first-pass lines without hastub, and its `exit=` values (those were `tail`'s), are superseded by the re-run.
- Figures not re-derived here: I measured only the default Haswell kernel. The SkylakeX, Sandybridge and Nehalem per-kernel values, the `tail` arm (carry 21) and the design's `stage` figure are quoted from the body without re-derivation.
- Finder's harness: the review packet names none. The finding comes from outside PR 3529, which has no finder harness. The arms reviewed here are the fixer's build of the design's evidence plan, and I disclose them as the fixer's.
- Class: no production shape is built. Each carry is closed on measurement, routed to its owner, or dismissed with a reason, and carry_audit routes all 5 items. No class enumeration is owed by a harness-only diff.
- Architecture: no production file changes, and the body reports archscore dS +0.0000 NULL. There is no budget, closure or claim movement to earn.
- CI: classify polled about every 75 s from 05:33Z. It read WAIT until 06:04:40Z, then `RED ... red: gate`. The only failing required run is pr-contract. Every other required context is success or skipped. Files: ev/classify.log, ev/pr-contract_tail.txt.

## Findings

none
