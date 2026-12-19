STATUS: FINAL
# D6 slice 1 of 3 — baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Seats owned (scopes.json `D6.seats`, 0-based index i with i mod 3 == 0): s1, s4, s7, s10.
Enumerator, per seat: `python3 tools/audit/text_ledger.py units --dim D6 --seat D6-<seat> --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`
universe=14286 (s1=4758, s4=3617, s7=2673, s10=3238). Findings: 23.

| part | seat | units (universe) | examined (part notes, first line) | findings |
|---|---|---|---|---|
| A | D6-s1 | 1099 | universe=1099 examined=1099 | 3 |
| B | D6-s1 | 1558 | universe=1558 examined=1558 | 5 |
| C | D6-s1 | 931 | universe=931 examined=931 | 5 |
| D | D6-s1 | 1170 | universe=1170 examined=1170 | 2 |
| E | D6-s4 | 3617 | universe=3617 examined=3617 | 3 |
| F | D6-s7 | 2673 | universe=2673 examined=2673 | 4 |
| G | D6-s10 | 3238 | universe=3238 examined=3238 | 1 |

Parts: A README/DISCLAIMER/ROADMAP/index.html/css/build_docs/ecl110/architecture/automations; B docs/configuration.md; C RELEASE_NOTES/heat-curve/setup; D how-it-works/dashboard-card; E www card js; F plan-2026-09-open-issues/CONTRIBUTING; G translations/fi.json.

Harness scripts and per-part notes (non-findings, coverage gaps) are mirrored in `parts/<X>/`; a finding's `harness` path under the scratchpad dir maps to `parts/<X>/<same relative path>`. Run harnesses from a worktree root at the baseline with `PYTHONPATH=tests/hastub`.

## Totals
universe=14286 examined=14286 (every unit read and classified; per-part counts above, from each part's notes.md first line). Findings: 23 (2 medium, 21 low). Non-findings examined: every unit not cited in a finding, ~14,100; the checks that held are grouped with their commands in `parts/<X>/notes.md`. Security/privacy findings: 0.

## Coverage gaps (reason)
- External links: developer.tibber.com, github.com/strutsfarm/ecl110, strutsfarm/heatpump_optimizer, tvofi/esphome-heating-monitor return 403 from the sandbox proxy, so they were not verified (parts A, C). Part B skipped three GitHub links because the finder contract forbids reading GitHub.
- Not checked: issue/PR state cited in dev/programme/plan-2026-09-open-issues.md (the contract forbids reading GitHub). Its friction and carried-findings sections got path/identifier sweeps plus a present-tense grep, not a close read (part F).
- RELEASE_NOTES.md: most historical claims about solver, learner and tooling were read but not re-run at their tags; only the cheap tag checks were run (part C).
- Translations (fi.json, and the card's 5 non-English languages): roughly 2900 behaviour sentences that carry no number, default or name were checked for meaning against strings.json/English, not each against the code (parts E, G).
- Behavioural UI prose in docs/dashboard-card.md and docs/how-it-works.md was judged by reading the deciding code, not by one executed check per sentence. Measured figures the docs quote were not re-run (part D).
- configuration.md: Luxtronik and GCHV register numbers come from outside this repository and were not checked. The pump-duty and disinfection paragraphs were checked only as far as their constants and main branch (part B).
- `text_ledger.py check --plant` was not run: no per-unit ledger was written in the text_ledger format (part C's rows.tsv is the nearest).

## Leads (outside a cell or without a harness; not findings)
- custom_components/heatpump_optimizer/quick_setup.py docstring says "eleven pages" (D5 comment pass).
- docs/architecture.md, `slot_drivers` row: says "five signed driver weights"; there are six when a room lift is configured.
- tools/site/build_docs.mjs footer: says a page "changes only when that file does", but the navigation is built from every document's title.
- custom_components/heatpump_optimizer/sysid.py: the `slab_unconfigured` refusal looks unreachable through ThermalParameters.
- Card wood alert says "hour" where the backend counts 15-minute steps. `learner_frozen_other` is also shown for the open-window pause. `receipt.covers` does not mention that fuel cost is subtracted.
- docs/configuration.md L716 repeats the phrase "predicted cost gets a real counterpart" (D5).
