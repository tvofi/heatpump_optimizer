Round-11 closure record, part of R11-CLOSEOUT-CLEANUP: mirrors the four round-11 state documents into main, which `closeout.py` step 1 (`step_in_main`) requires, and classifies them for the layout guard as round 10's were. It closes nothing by keyword and leaves #3394 open.

## Summary

- **State docs.** `python3 tools/audit/seat/state_docs.py --repo tvofi/heatpump_optimizer --roster-ref origin/handoff/audit-r11-roster --mirror dev/programme/round11/state` (dry run, no `--push`) writes `PLAN-TABLE.md`, `FLOW-BOARD.md`, `RESUME-CURRENT.md` and `NEXT-SESSION-PROMPT.md` (`state_docs.DOC_NAMES`) from roster `handoff/audit-r11-roster` at `116f165aee62fa654af6747793b957924daedb88`. That roster tip carries the round-end triage's dispositions (`dev/programme/triage/r11-roundend.md`, #4344) for the twelve deferred groups and the post-closure group R11-POSTCLOSE-HANDOFF. The four files are regenerated, not hand-edited. Regenerate them at the closeout run if the roster moves again before it (the same command).
- **`tests/layout.json` (code-owned) gains `dev/programme/round11/**` in the `dev/programme` placement globs and `dev/programme/round11/` in `historical`**, as round 10's closure record did (`git log -S'dev/programme/round10/' -- tests/layout.json`: f424d993d1, 5c72ace040). Without it `tests/layout.py --guard` refused 5: four `placement` lines (0 categories) and one `new-reference`, because the generated `PLAN-TABLE.md` quotes a roster brief that cites the retired `tools/audit/README.md`. A frozen round's state docs are a historical record. This file needs the owner's approving review.
- **The bare ref.** `closeout.py`'s dry plan names one bare citation, `fix/r11-carry-loop-ledger`, cited by `dev/programme/rosters/wave-r11-groups.json` alone (`git grep -n fix/r11-carry-loop-ledger origin/main -- .claude .github dev/governance dev/programme/rosters CLAUDE.md AGENTS.md README.md` prints that one line). It is the `resume.branch` of R11-CARRY-LOOP-LEDGER, retargeted on the roster branch to `archive/fix/r11-carry-loop-ledger` (`roster_edit.py set-resume --field branch`). The tag exists at the branch's own sha, 46b4e4d8df (`git ls-remote origin refs/heads/fix/r11-carry-loop-ledger refs/tags/archive/fix/r11-carry-loop-ledger`). Nothing else in the tree cites it, so this pull request carries no retarget. The citation leaves main when the roster lands there, which is the orchestrator's landing step.
- The new files are under `dev/programme/`, which `tests/closure.py` keeps INERT, so `tests/entities.py` classifies them.

## Head

`603724a4ebcd9998f1feed784a3522f1eebe175a`, on `origin/main` `b29766d502`. Read the diff three-dot.

## Mutation proof

n/a: record files and one layout classification only; no production, test or instrument code.

## Null control

Without the `tests/layout.json` lines, `python3 -I tests/layout.py --guard --base b29766d502` at 318c5567aa printed `layout: GUARD: 5 refusal(s)`. With them, at 603724a4eb, it prints `0 refusal(s)`.

## Figures

- `python3 -I tests/layout.py --guard --base $(git merge-base origin/main HEAD)` prints `layout: GUARD: 0 refusal(s) against b29766d502e0`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r11-closeout-cleanup-state --commits HEAD --over origin/main` exits 0.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` (local, Darwin; `uptime` during the run: load averages 20.77 23.34 24.74) prints `MODE: SCOPED -- 2 script(s) run, 41 scoped out.`. env_drift, closure selftest, layout and harness_headers are ok. `tests/entities.py` printed `3 of 3237 ENTITY CHECKS FAILED`. The FAIL lines that sit outside a check's own negative-control fixtures are `hb:positive_control` (the py-spy sample timed out at 0.5 s) and two coverage-stage checks that drive `tests/run.sh` with a late-writing stub. This diff touches neither `tests/nightly_ha.py` nor `tests/run.sh`, and main's Linux CI at b29766d502 reads `tests / fast (3.14, 1/4)` to `(4/4)` success. Treat this PR's CI as the authority for these three.
- `node tools/policy/brief_lint.mjs` at this head prints `TOTAL: 0 error(s) across 43 file(s)` and exits 0.

## Red checks

none known on GitHub at this head (no run yet); the orchestrator reads the check-runs. Local Darwin reds are under Figures.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
