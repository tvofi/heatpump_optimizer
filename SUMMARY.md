STATUS: FINAL

# D6 slice 2 of 3: R12 pre-intake finder

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (a detached worktree; never another sha).

Slice rule: `dev/audit/config/scopes.json` gives D6 a `seats` list of 11 (s1..s11). This slice owns every 0-based index i with i % 3 == 1, which is **s2, s5, s8, s11**.

## Items covered (universe=15387 examined=15387)

Each line below is one enumerator, run from the baseline root:

| seat | enumerator | universe | examined | ledger check (`text_ledger.py check --dim D6 ledger_<seat>.tsv --seat D6-<seat> --repo . --ref HEAD --plant`) |
|---|---|---|---|---|
| s2 | `python3 tools/audit/text_ledger.py units --dim D6 --seat D6-s2 --repo . --ref HEAD` | 5055 units / 111 files | 5055 | rows=5055 claims=2852 true=2707 false=22 stale=9 unverifiable=114 unrowed=0 orphan=0 malformed=0 plant_refused=1 |
| s5 | `... --seat D6-s5 ...` | 3877 units / 165 files | 3877 | rows=3877 claims=2667 true=2176 false=25 stale=54 unverifiable=412 unrowed=0 orphan=0 malformed=0 plant_refused=1 |
| s8 | `... --seat D6-s8 ...` (translations/sv.json) | 3235 | 3235 | rows=3235 claims=2194 true=2191 false=3 stale=0 unverifiable=0 unrowed=0 orphan=0 malformed=0 plant_refused=1 |
| s11 | `... --seat D6-s11 ...` (translations/nb.json) | 3220 | 3220 | rows=3220 claims=2110 true=2100 false=3 stale=0 unverifiable=7 unrowed=0 orphan=0 malformed=0 plant_refused=1 |

The ledgers are `ledger_s2.tsv`, `ledger_s5.tsv`, `ledger_s8.tsv` and `ledger_s11.tsv`: one row per unit, with the executed command, its result, the verdict and the truth. Each chunk's method and its non-findings are in `notes/<chunk>.notes.md`.

The work was split across 12 parallel sub-seats:
- strings.json in two halves;
- services.yaml, manifest.json, hacs.json, blueprints/** and docs/img/**;
- the dimension briefs and criteria;
- the role contracts;
- the policy docs: CLAUDE.md, the rules, the READMEs, skills, workflows and archscore;
- HANDOVER.md, INSTRUMENTS.md and sweep_template.md;
- the instrument pages;
- sv.json in two halves;
- nb.json in two halves.

## Findings: 37 (7 medium, 30 low; none critical or high)

`findings.jsonl` holds one object per phenomenon. Duplicates were merged:
- The solar-aperture "a third" bound across strings.json, sv.json and nb.json is one finding, D6-k2-36.
- The two role-contract `docs/decisions/` paths are one finding, D6-k2-20.

How to run a harness:
- Run every harness from the baseline root, with `H` set to a checkout of this ref. Scripts are under `harnesses/`.
- Each harness was re-run from `harnesses/` at assembly and reproduced its baseline reading, with two exceptions that were not re-run:
  - D6-k2-6: its harness calls `gh`, which is the defect.
  - D6-k2-23: its harness runs archscore `vector.py` (about 35 s).
- Each finding records both perturbation readings and a null control, as the sub-seat ran them.

Medium findings:
- D6-k2-1, `economy_mode_on_price_peak` blueprint: it calls the current-price sensor "the hourly spot price". The sensor publishes spot price plus the grid fee.
- D6-k2-2, D17.md: it places the weekend and holiday comfort fields on the away step as `option` lines. They sit in the comfort step's sections.
- D6-k2-3, tests/README.md: five stale statements. They cover the golden fixture count (55 vs 57), the skip-diff `closures` behaviour, generated `.mdc` named as the policy, `SLOW_GATED` described as a tuple, and "PR-only" scoping.
- D6-k2-4, HANDOVER.md: 38 false or stale rows against the tree.
- D6-k2-5, sweep_template.md: wrong caps (10/99 vs 20/20), wrong optionality, and `until=` where the tool takes `value=`.
- D6-k2-6, cloud_relay.sh.md: it says `--self-test` runs offline. The self-test makes 38 `gh` calls.
- D6-k2-7, strings.json `pump_duty_mode` and `heat_pump_mode_entity`: they say Off and Observe never write the operating mode. With No cooling circuit on, `supply_hold.return_heating` writes it under both.

## Non-findings examined

There are 14,906 rows that are true or no-claim, from checks that held. The notable ones are listed per chunk in `notes/`. Examples:
- All service fields, defaults and ranges agree with the voluptuous schemas.
- The blueprint entity ids match `tests/entities.py:collect`.
- Every `{placeholder}` in sv.json and nb.json matches en.json.
- `tests/doc_claims.py` reported ALL 475 checks PASSED.
- The `--self-test` of all 139 instruments was run.

## Coverage gaps (each counted as unverifiable rows in the ledgers, with the reason)

- GitHub-side state: open PRs, issues, run ids, merge history. The finder may not run `gh`. Most of s5's 412 unverifiable rows are this, plus verbatim owner rulings in HANDOVER.md and RULINGS.md.
- The 14 `structure` hashes in docs/img pages.json need a headless browser.
- Setup captures 02 and 04–08 were not compared field by field.
- The manifest `categories` key and the HA-core behaviour cited in the services.yaml header need HA core or hassfest.
- External or physical facts in strings.json: tariffs, Nord Pool timing, COP ranges, vendor behaviour. There are 53 such rows in strings_00 and 24 in strings_01.
- The "Until version 5.1.7" sentence in 7 nb texts: RELEASE_NOTES.md has no 5.1.7 entry, so nothing in the tree decides it.
- strings_01 checked its 469 sentences with no number in them more lightly. It confirmed each key exists and read the code using it, but did not run a harness per qualitative clause.
- The `tests/entities.py:collect` full sweep timed out (over 5 minutes) for strings_01. A literal-presence check was substituted.
- The `RULINGS.md` "Current mandate ... until 2026-12-15" line is past its date at the baseline. Confirming an extension needs GitHub.

## Leads for other seats (not findings here)

- D5/D10, translations/sv.json:201: a stray Chinese token, "inte真的värmer".
- D5/D10, sv.json and nb.json: several strings leave out an English sentence; nothing they say is false.
- D5/D10, nb.json: "redacted" is translated as "redigerte" (edited).
- D11: RULINGS.md:418-420 says merges go through `merge_pr.sh` with no standing merge seat. orchestrator.md and standing-merge.md still describe the train.
- D17: `d17-features --kind option` leaves out every option field that sits inside a section.
- Seat holding INSTRUMENTS.md's "Every `--self-test` runs offline": that sentence is false for cloud_relay.sh (D6-k2-6).
- The base issue `issues.comfort_band_contradiction` text is never raised, because coordinator.py always passes a variant key.

DX0 (owner-only) matters found: 0.
