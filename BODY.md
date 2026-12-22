Set `thresholds.<key>.value` from `null` to `0.2` in `dev/audit/config/objective.json` for `closure_slip_ceiling`, `band_lead_time`, `band_closure_slip`, and `band_tokens_per_change`, implementing the owner ruling (`tvofi: "Set 0.2 where proposed"`) recorded on cards `E12-T-closure_slip_ceiling`, `E12-T-band_lead_time`, `E12-T-band_closure_slip`, and `E12-T-band_tokens_per_change` in `dev/audit/yardstick/round12/EVALUATION.json` (source `15632f0f71` on `handoff/r12-evaluation`). `band_model_gap` remains `null` (no `proposed` value; card `E12-T-band_model_gap` is `rejected`). `product_green_floor` remains `0.9`, and every `proposed` and `unit` entry is unchanged. Plan shape: `ADR-R12-025`.

**Owner-only path:** `dev/audit/config/objective.json` is owner-only per its own `_rule` ("Only the owner changes this file (CODEOWNERS).") and `.github/CODEOWNERS` (`/dev/audit/config/objective.json @tvofi`).

Note: `check_scopes.py --round 12` continues to report the four `E12-T-*` cards as `PARALLEL` until merge records each card's `merged` SHA in `dev/audit/yardstick/round12/EVALUATION.json` (expected post-merge step; `0 gap(s)` before and after).

## Head

`1b5f7b041518a02209b651ae805b4b95d662b7b5` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T15:47:28Z`).

## Mutation proof

JSON data-only diff: 4 lines in `dev/audit/config/objective.json` (`"value": null` -> `"value": 0.2`); no `.py` lines added outside `tests/` and `dev/`, so `mutant_run.py` draws no line mutants. Reverting each key independently back to `null` in-memory flips the reader predicate from `True` to `False` (`python3 -I -c 'import copy, json, sys; from pathlib import Path; sys.path.insert(0, "tools/audit/seat"); import plan_audit; head = json.loads(Path("dev/audit/config/objective.json").read_text())["thresholds"]; checks = [("closure_slip_ceiling", lambda th: th["closure_slip_ceiling"]["value"] == 0.2), ("band_lead_time", lambda th: plan_audit.moved("lead_time", 10.0, 2.0, th) == "down"), ("band_closure_slip", lambda th: plan_audit.moved("closure_slip", 10.0, 2.0, th) == "down"), ("band_tokens_per_change", lambda th: plan_audit.moved("tokens_per_change", 10.0, 2.0, th) == "down")]; print("HEAD:", {k: fn(head) for k, fn in checks}); [print("REVERT " + k + "->null:", fn({**copy.deepcopy(head), k: {**head[k], "value": None}})) for k, fn in checks]'`):

```text
HEAD: {'closure_slip_ceiling': True, 'band_lead_time': True, 'band_closure_slip': True, 'band_tokens_per_change': True}
REVERT closure_slip_ceiling->null: False
REVERT band_lead_time->null: False
REVERT band_closure_slip->null: False
REVERT band_tokens_per_change->null: False
```

## Null control

At `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`), all four modified threshold values are `None`: `plan_audit.moved(term, 10.0, v, base)` returns `None` for `lead_time`, `closure_slip`, and `tokens_per_change` at `v` in `{2.0, 11.0, 13.0}`, and `round_metrics.slip_line` reports `ceiling unset, undecided` at both `1.21` and `0.15` days/day. Unchanged keys stay unchanged: `product_green_floor` stays `0.9`, and `band_model_gap` stays `None` (`regret_oracle.band(Path("."))` returns `None`).

## Figures

- `git diff --stat origin/main...HEAD` -> `dev/audit/config/objective.json | 8 ++--` (4 insertions, 4 deletions; only `value` changes from `null` to `0.2`).
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --round 12` -> `rc=0`, `ok start evaluation round=12: 0 gap(s), 17 card(s) beside the finders` (same at `a8912b46825f`).
- `python3 -I tools/audit/seat/plan_audit.py --self-test` -> `plan_audit self-test: 112 checks, 0 failed` (`rc=0`).
- `python3 -I tools/audit/regret_oracle.py --self-test` (baseline) -> `SELF-TEST passed (64 arms)` (`rc=0`).
- `python3 -I tools/audit/seat/round_metrics.py --self-test` (baseline) -> `round_metrics self-test: ok (with mutants)` (`rc=0`).
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (`rc=0`).
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py` -> `plan reason codes, price provenance and slot energy OK` (`rc=0`).
- `node tests/card.mjs` -> `ALL CARD CHECKS PASSED` (`rc=0`).
- `PYTHONPATH=tests/hastub python3 -u tests/entities.py` -> `ALL 3254 ENTITY CHECKS PASSED` (`rc=0`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` (`rc=0`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/entities.py`, `tests/plan_view.py`, `tests/card.mjs`).
- `plan_audit.moved` base (`a8912b46825f`) vs head (`1b5f7b041518`):
  - `lead_time` `(10.0, 2.0)`: `None` -> `'down'`; `(10.0, 11.0)`: `None` -> `'tie'`; `(10.0, 13.0)`: `None` -> `'up'`
  - `closure_slip` `(10.0, 2.0)`: `None` -> `'down'`; `(10.0, 11.0)`: `None` -> `'tie'`; `(10.0, 13.0)`: `None` -> `'up'`
  - `tokens_per_change` `(10.0, 2.0)`: `None` -> `'down'`; `(10.0, 11.0)`: `None` -> `'tie'`; `(10.0, 13.0)`: `None` -> `'up'`
- `round_metrics.slip_line` synthetic probe (base `None` vs head `0.2`):
  - `slip=1.21`: `ceiling unset, undecided` -> `over the ceiling 0.2`
  - `slip=0.15`: `ceiling unset, undecided` -> `within the ceiling 0.2`
- `regret_oracle.band(Path("."))` -> `None` (`band_model_gap` remains `null`).

`PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh` output verbatim (body updated afterward only to add this output and `tests/entities.py`, then re-checked with `prepr.sh --body-check`):

```text
  ok       body path              not directly in a shared root
  ok       merge-base             [0s] a8912b46825f7ab650b45c172e1630d8f8c82538
  ok       receipt                RECEIPT: none: not-ancestor
  ok       transport              [0s] no commit since the merge base writes under tools/audit/handoff/ handoff/
  ok       gate priority          0 (env, .gate-priority, then the critical-path default)
  ok       gate mode              [1s] MODE: SCOPED
  ok       policy_lint            [104s]  FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/ 
  skip     mutants                the diff changes no file mutants reads -- no hit in its declared path list; the closure table maps all 1 changed file(s), so no read is reached
  ok       rules_sync             [0s] RULES-SYNC ok: every generated rule is the generated form of its source
  ok       fragments              [1s] FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 4 script(s)
  ok       hooks                  [11s] HOOKS ok: 4 wired hook(s) exist and pass their own --self-test
  ok       codeowners_gap         [4s] RESULT uncovered_files=0 count 
  ok       machinery ratchet      [54s]  ok nonproduction_merges 399 <= 454 + band 5; ok churn_per_kilo_product_lines 14737 <= 34898 + band 3636; ok target nonproduction_merges 399 <= 406 + band 5 (363 merge(s) past anchor 95e30c6d40ec, 48 down per 290);
  skip     brief_lint             no pinned path changed, so CI's briefs job reads this head's copy
  skip     field coverage         the diff changes no file field coverage reads -- no hit in its declared path list nor in the measured closure(s) of tests/structure.py; the closure table maps all 1 changed file(s), so no read is reached
  ok       agreement lane         [37s] AGREEMENT ok
  ok       register check         [2s] fold_ledger: 0 violation(s)
  ok       temp paths             [1s] tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since a8912b46825f
  ok       ref privacy            [2s] ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 4 line(s) added since a8912b46825f judged, 0 refused
  ok       shell hazard           [0s] no shell hazard on an added tools/**/*.sh line
  ok       inline walks           [3s] every inlined repo_root walk matches the canonical helper
  ok       pinned graders         [0s] 
  skip     self-test              no change to prepr.sh, a program it names or its fixtures
  skip     wave-script            no change to the script, the checker, the rosters, the briefs or a pinned path
  ok       no version edit        [0s] 
  ok       claim files            [0s] byte-identical to origin/main
  ok       claims hygiene         [0s] claims hygiene: a8912b46825f7ab650b45c172e1630d8f8c82538 ok
  skip     closures               PREPR_SKIP_CLOSURES is set -- closures-autofix is the only check left
  ok       ci predict             [481s] CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen unless a changed file's own self-test makes it)
  ok       merged structure       [72s] STRUCTURE RATCHET PASSED (tests/structure.py at 1b5f7b041518, HEAD merged with origin/main)
  skip     diff mutants           MUTANT_CMD unset -- set it to the group's self-test or features_block.py call (fixer.md step 2)
  skip     no-copies              the diff changes no .py under tests/ or custom_components/, so no test can newly share a production name
  ok       layout guard           [0s] layout: GUARD: 0 refusal(s) against a8912b46825f
  ok       throwaway git          [0s] throwaway_git: 0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD
  skip     claims register        no change to anything the claims generator reads
  ok       preflight              [1s] 
  ok       pr-body                [1s] PR-BODY: 0 error(s) in /tmp/hpo-r12-objective-thresholds/BODY.md -- no budget leaf raised over a8912b4682...1b5f7b0415
  ok       figures                [0s] FIGURES: 12 resolved, 1 not verified, 0 refused
  ok       figure blocks          [1s] figure_block verify: 0 stored block marker(s) refused
  ok       carry                  [0s] CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s), at origin/handoff/audit-r11-roster 1b269844fb
  info     carry targets          no roster group answers for branch 
  skip     unpinned sites         the diff adds no unpinned mutation site
  skip     push order             HEAD is detached, so no branch of this repository is the pull request's head
  skip     ancestry reds          HEAD is detached or the branch unnamed, so no remote branch of this repository is the pull request's head
  ok       receipt                1b5f7b041518 written for body_push.sh's Prepr: trailer
  ok       receipt ref            f0b7ad5c5a93a112e2c44707c7ecd4c95ad2792c-code-724ca9d11af32a31a1861e8abb0ac62d18cf92a5 written (lanes code)
PRE-PR: 1b5f7b041518a02209b651ae805b4b95d662b7b5 0000000000000000000000000000 rc=0 elapsed=783s; full log: /tmp/prepr-log.MLCRBA7e (PREPR_VERBOSE=1 prints it on stdout)
```

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
