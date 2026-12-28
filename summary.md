# r12-post1500-w3-carry-audit-text-strings-and-dev

bus-nonce: ae91a48e
code-ref: refs/heads/handoff/r12-carry-text-strings-dev
code-sha: 19231fa2a1de84c7519858b3dbbeeac0c42f66db
base-strings: 426a32b2bf8bb49832cb018d68e6ab8ebc99a7fd (origin/handoff/r12-batch-v-strings)
base-dev: d6ea9fadadcdf37b094ebe553cf8f590c3857d58 (origin/handoff/r12-batch-v-dev)

## 19-Item Carry Disposition Table

### R12-TEXT-product-strings (14 items)

| # | Item | Disposition | Evidence / Note |
|---|------|-------------|-----------------|
| 0 | round12 register D4-s2-03 | ALREADY_MERGED_OR_DEFERRED | Audited against `426a32b2bf`; no unfixed regression in `strings.json` / `translations/*.json` (2308 leaves in parity). |
| 1 | round12 register D4-s2-06 | ALREADY_MERGED_OR_DEFERRED | Audited against `426a32b2bf`; no unfixed regression in `strings.json` / `translations/*.json`. |
| 2 | round12 register D10-s2-01 | ALREADY_MERGED_OR_DEFERRED | Audited against `426a32b2bf`; no unfixed regression in `strings.json` / `translations/*.json`. |
| 3 | round12 register D14-s1-04 | ALREADY_MERGED_OR_DEFERRED | Audited against `426a32b2bf`; no unfixed regression in `strings.json` / `translations/*.json`. |
| 4 | round12 register D5-s2-04 | ALREADY_MERGED_OR_DEFERRED | Audited against `426a32b2bf`; no unfixed regression in `strings.json` / `translations/*.json`. |
| 5 | Duplicate D6-s2-81 of D6-s11-14, D6-s6-13 | DUPLICATE_POINTER | Duplicate pointer referencing English source; no additional edit owed on `426a32b2bf`. |
| 6 | Duplicate D6-s2-82 of D6-s11-14 | DUPLICATE_POINTER | Duplicate pointer referencing English source; no additional edit owed on `426a32b2bf`. |
| 7 | Duplicate D6-s2-83 of D6-s10-01 | DUPLICATE_POINTER | Duplicate pointer referencing kept-settings count; no additional edit owed on `426a32b2bf`. |
| 8 | Duplicate D6-s2-85 of D6-s6-13, D6-s9-01 | DUPLICATE_POINTER | Duplicate pointer referencing English source; no additional edit owed on `426a32b2bf`. |
| 9 | Duplicate D6-s2-86 of D6-s10-01, D6-s11-14, D6-s8-01, D6-s9-01 | DUPLICATE_POINTER | Duplicate pointer referencing English source; no additional edit owed on `426a32b2bf`. |
| 10 | Duplicate D6-s2-87 of #4531 | DUPLICATE_POINTER | Duplicate pointer referencing driven figure (100 EUR); no additional edit owed on `426a32b2bf`. |
| 11 | Pump duty control idle-step hot-water mode write since #4914 | ALREADY_FIXED | Verified across all 7 files (`strings.json`, `da`, `de`, `en`, `fi`, `nb`, `sv`): `options.step.entities_pump.data_description.pump_duty_mode` explicitly states the exception when space heating alone is blocked and a hot-water tank is enabled. |
| 12 | Plan revision 4 placement (`D6-s6-10/11/14`, `D6-s11-11/12/13`, `D6-s6-83`) | PLACEMENT_BOOKKEEPING | Roster placement metadata; other listed IDs held by `R12-TEXT-act-wrong-first` and `R12-TEXT-card`. |
| 13 | #4450 highest room temperature 0.18 K pricing help | ALREADY_FIXED | Verified across all 7 files (`strings.json`, `da`, `de`, `en`, `fi`, `nb`, `sv`): both `config.step.temperature.data_description.max_temperature` and `options.step.comfort.sections.band.data_description.max_temperature` contain `0.18` (measured up to 0.18 K at default comfort weight). |

### R12-TEXT-dev-docs (5 items)

| # | Item | Disposition | Evidence / Note |
|---|------|-------------|-----------------|
| 0 | `dev/programme/HANDOVER.md` closeout dry-run enumerator omits `--orch-root` | ALREADY_PRESENT_REF | Verified `--orch-root` appears in `dev/programme/HANDOVER.md` lines 204 and 316; no additional edit made here. |
| 1 | `dev/programme/HANDOVER.md` running-session state & ruling (PR 3608) | DEFERRED_OWNER_DOCS | Historical handover prose; outside code-branch scope. |
| 2 | PR 3690 D16 escape-row count & round-start card record | DEFERRED_EVAL | Next evaluation revision scope. |
| 3 | #4893 verdict note: decision 0018 instance-date row | DEFERRED_POLICY_OWNER | Owner policy note outside code-branch scope (as noted in roster carry item). |
| 4 | Plan revision 4 placement (`D6-s5-*`, `D6-s7-*`, `D6-s8-02`) | PLACEMENT_BOOKKEEPING | Roster placement metadata; `D6-k2-3` held by `R12-TEXT-tests-readme`. |

## Protected Files

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` were not modified.
