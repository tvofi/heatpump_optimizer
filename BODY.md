R11-OWNER-LEGAL-STRINGS (owner order 2026-12-03; carried from R11-OWNER-LEGAL-RISK, item d1442386). Carry 0 (from r11-owner-legal-risk, body item d1442386: no notice on the first setup screen, legionella health facts in the product's voice, "guarantees" in the hot-water strings) is built in this diff, all three parts. The UI strings stop speaking legal risk in the product's voice, in `strings.json` and the three translations:

- config step `user`: the description gains the experimental, hobby-project, no-warranty, own-risk notice of `DISCLAIMER.md`'s opening paragraphs (README's `[!WARNING]` wording from #4050, shortened to the screen).
- `dhw` / `hot_water` step description, `dhw_schedule_enabled` (label, help, and the `set_thermal_parameters` service field) and `dhw_min_temperature`: "guarantees / guaranteed / garantiert / garanterar" becomes what the plan aims for. The label is now "Only plan hot water for set times".
- `dhw_legionella_enabled` and `dhw_legionella_temperature` help (setup and options): no health fact ("kill legionella bacteria", "Strongly recommended") and no recommended value ("60 °C is the usual recommendation"). Both now point to local guidance and the installer. The prefill steps' register-read help is left alone because it describes a register, not the cycle.

Pins and quotes moved in the same diff: `docs/configuration.md` (the hot-water step paragraph and both settings tables), `docs/img/setup/01-first-screen.png` (re-rendered: it shows the user-step description), `docs/index.html` (that `<img>`'s height 1716 -> 1906, and the alt text) and `docs/setup.md` (the same alt text).

The capture is redrawn by `docs/img/setup/render_first_screen.mjs`, new in this diff. The original renderer was a scratch driver that never landed (b29db6feea's message), so the next string change could not regenerate the PNG; the script draws the step from `translations/en.json` and the manifest name. The replaced PNG was already stale: its name help read "Shown in front of every sensor this integration creates.", which en.json no longer carries. It lives under the `docs/` prefix `tests/closure.py` treats as INERT. Its PNG is a `doc_claims.py` read, which the scope selected and which passes at the new height.

Test: `tests/entities.py` gains four per-language checks next to the history-marker check (fixer.md step 2; the checks read the shipped string files, not a copy): the notice markers in `config.step.user.description`; no leaf matching the language's promise stem (`\bguarant`, `garantier`, `\bgaranter`, so the Swedish notice's noun `garanti`, meaning warranty, stays legal); exactly four anti-legionella help texts found (the census asserts its own precondition); and none of them matching a health marker or missing the local-guidance and installer markers. The marker sets are a design choice: an owner rewording that drops a marker fails on purpose, and the markers move with that wording.

Alternatives: deleting the legionella help outright was rejected, because `tests/entities.py`'s "every labelled flow field has a data_description" refuses a field without help (#828). Pinning each string verbatim was rejected: it would pin one wording, not the class "no UI text guarantees an outcome", which the stem rule enumerates.

## Head

8dd524eeb4b8b6544232d3c79dcf2b6e2d5a2720, cut from origin/main fe7c7b1689a04af32e960d6a7f3dd0c1ecf8efa8, measured 2026-12-03T19:19Z.

## Mutation proof

The fix reverted by hand, one shape per mutant: `--spec` mutants because `--probe` cannot measure a JSON file (see `## Friction`). Each `old` occurs once at the head. Run: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --in-place --spec <spec> --cmd 'python3 tests/entities.py'`, rc=0:

```
SURVIVED NULL
KILLED sv-notice-revert
KILLED de-min-temp-guarantee-revert
KILLED de-legionella-health-revert
```

- `sv-notice-revert`: `translations/sv.json` `config.step.user.description` with the notice sentence removed (the base text).
- `de-min-temp-guarantee-revert`: `translations/de.json` `config.step.dhw.data_description.dhw_min_temperature` back to "... garantiert erreicht."
- `de-legionella-health-revert`: `translations/de.json` `config.step.dhw.data_description.dhw_legionella_enabled` back to "... dass Legionellen abgetötet werden. Dringend empfohlen."

No added `.py` line lies outside `tests/`, so `mutant_run.py --list --diff` draws no mutant and `prepr.sh`'s `MUTANT_CMD` arm has nothing to draw.

## Null control

The base strings run against the head's test. A worktree at the head with `custom_components/heatpump_optimizer/strings.json` and `translations/` checked out from fe7c7b1689, run as `PYTHONPATH=tests/hastub python3 tests/entities.py`, exits rc=1 with each new check red in all four files: the notice missing (all four markers per file); `no UI text guarantees an outcome` at 9 leaves per file; the legionella help failing at all four texts per file. `four anti-legionella help texts are found` and the marker-table check stay ok there. Those two are preconditions, not the defect. The same run also prints `the configuration reference names every shipped options field [... hot_water.dhw_schedule_enabled]`, because the head's docs carry the new label while the base strings carry the old one. That control shows the doc pin follows the label. At the head the same script exits rc=0.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 14 script(s) run, 24 scoped out.`; each script in `$D/scope.run` was run with `PYTHONPATH=tests/hastub` at the head, all rc=0: arch_score_head.py, config_flow_steps.py, deployment_shape.py, doc_claims.py, entities.py, env_drift.py, features.py, features_plan.py, features_surface.py, golden.py, harness_headers.py, md_tables.mjs, plan_view.py, card.mjs.
- run_always (`tests/run.sh`'s lines this diff reaches): `PYTHONPATH=tests/hastub python3 tests/closure.py selftest`, `python3 tests/layout.py` and `python3 tests/env_drift.py --claims-only origin/main`, each rc=0 at the head.
- Ratchet: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (recorded_at b622014654b3).
- Class enumeration (fixer.md step 8), the promise class: the enumerator is the new `no UI text guarantees an outcome` check in `tests/entities.py` (`PYTHONPATH=tests/hastub python3 tests/entities.py`), which walks every string leaf of the four files and, run on the base strings (the null control above), names 9 leaves per file (config dhw description, `dhw_schedule_enabled` label and help, `dhw_min_temperature` help, the same four under options `hot_water`, and the service field). All are closed in this diff, and the check is ok at the head in all four files. The wider `guarant|garant` pattern still matches one head leaf, sv `config.step.user.description`'s `garanti`: the warranty disclaimer itself, which the Swedish verb-stem rule leaves legal by design.
- Class enumeration, product prose outside the strings: `git grep -n -i guarant -- README.md docs ':!docs/site/fonts'` at the head returns 14 lines. Disposed: README.md:1260 (the disclaimer's definition of "guaranteed"), docs/architecture.md:395 (an HA version bound), docs/configuration.md:1083, docs/dashboard-card.md:484 and docs/how-it-works.md:1519 ("not a guarantee", disclaimer direction). Carried below, as outcome promises about hot water in the product's voice: README.md:88, README.md:1060, docs/configuration.md:1517, docs/dashboard-card.md:162, docs/how-it-works.md:460, docs/img/model/dhw-demand-windows.svg:51 with its generator docs/img/model/make_model_figures.py:278, and docs/index.html:414 and :494 (product-page quotes of README.md:88).
- Capture: `node docs/img/setup/render_first_screen.mjs` prints `docs/img/setup/01-first-screen.png: 1360x1906`; the `<img>` in docs/index.html carries `width="1360" height="1906"`, and `tests/doc_claims.py` (whose image-size arm reads the PNG's IHDR) is rc=0.

## Red checks

none

## Forward-carry

- Hot-water outcome promises in product prose (README.md:88 and :1060, docs/index.html:414 and :494 quoting README.md:88, docs/configuration.md:1517, docs/dashboard-card.md:162, docs/how-it-works.md:460, the dhw-demand-windows.svg label and its generator make_model_figures.py) still say guaranteed, where this diff's UI strings now say aims for. The enumerator is `git grep -n -i guarant -- README.md docs ':!docs/site/fonts'`, re-measured at the reader's own merge base. Any rewording moves README and the product page together, because `tests/doc_claims.py` pins each product-page sentence to its README source. Carry: dismissed: README.md:1260, landed by R11-OWNER-LEGAL-RISK, qualifies every guaranteed in the documentation as describing the design, not a promise, and the owner order scoped this group to the UI strings; R11-SEAM-product-text is the owning seam if the owner rules the prose too, a destination `carry_audit.py` cannot parse (see Friction)

## Friction

- fixer.md: cost: `mutant_run.py --probe` cannot prove a mutant in a JSON file. `--diff` draws no mutant on a JSON line (`--mutant 'custom_components/heatpump_optimizer/translations/sv.json:6 LINE_REVERT'` is refused with "is not a mutant this diff draws"). With `--spec`, rule B's inert edit appends a comment line, which leaves the file invalid JSON, so every check that parses it reads VACUOUS (`the killing check also fails on an inert edit of .../de.json`). The proof above uses the `--spec` arm with its NULL mutant instead. Carry: dismissed: one string-only fix, and the `--spec` arm with its NULL control measures the same kill; a JSON-aware inert edit is worth building only if string fixes recur
- carry_audit.py: contradiction: prepr.sh's `carry targets` line lists R11-SEAM-product-text as a valid `Carry:` target, but `carry_audit.py`'s group pattern `[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+` admits no lowercase segment, so a marker naming it reads UNROUTED (`check --body <body> --pr-group R11-OWNER-LEGAL-STRINGS` at origin/handoff/audit-r11-roster: the same item naming R11-CLOSEOUT-CLEANUP reads 2 routed, 0 unrouted; naming R11-SEAM-product-text reads 1 routed, 1 unrouted). Every mixed-case R11-SEAM group is unreachable as a carry destination. Carry: dismissed: reported here for the orchestrator; carry_audit.py belongs to no live group's files, and this group's own carry needed no seam destination
