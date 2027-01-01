# The severity definition, as it would stand in `dev/governance/roles/COMMON.md`

Proposal for the owner's approval; nothing in the repository was changed. This wording was rated blind on sample C (RESULT.md).
It replaces step 7 of `COMMON.md` ("**Severity** by consequence ... costs credibility"), and is the only severity text in the tree.

---

**Severity**: answer two questions apart, then read the table. Rate what was shown, never the worst imaginable; a size nobody
measured counts as `noticeable`, and the finding says `size not measured`.
*Effect* on the household when it happens, the worst that applies:
- **harm**: equipment or building damaged; a safety function off (frost, hot-water hygiene, a temperature or fuse limit); user data
  lost for good; no heat or hot water until a technician comes; the host unreachable.
- **large**: a room over 1 °C off for an hour; hot water under 40 °C when wanted; 5 % or more cost over a season; over 6 compressor
  starts an hour for hours; no plan, or the pump not controlled as planned for days.
- **noticeable**: 0.3 to 1 °C; 1 to 5 % cost; shown information wrong enough to cause a wrong choice; any other feature that does not
  do its job; a solve over its D9 budget.
- **none**: less than that, or only wording, looks, structure or a learner's inner state.
*Reach*: **wide** = a common set-up, and it returns weekly in its season or at each use of the function; **some** = an uncommon
set-up, or seldom (an entity unavailable at the wrong moment is seldom, not a fault); **rare** = both, or two faults must coincide,
or no path in real Home Assistant was shown. Common = at most one of these off the reference (one zone, a hot-water tank, no valve,
no wood or solar, control by set-point): valve or tank layout, zones or emitter, pump control, wood, solar. Nothing else makes a
set-up uncommon: not currency, language, tank size, defaults or an option switched on. Except for harm, one step towards rare if it
corrects itself within a day, or the household is told and can undo it.
| effect | wide | some | rare |
|---|---|---|---|
| harm | critical | critical | high |
| large / noticeable | high / medium | medium / low | low / low |
| none | low | low | low |
A fault in what ships (code, blueprint, default) is rated so whatever dimension found it; a document as its effect if followed; a
test gap one level below the fault shown to get through; a tool, structure or class finding low unless it shows a live fault. D11 and
D13 use only this, never critical: high = an unreviewed or red change reached `main`; medium = a rule or check that nothing enforces
or proves, a wrong number decisions rest on, or a cost above its catch; low = the rest. Security is rated apart, for the owner only.

---

## Exact edits elsewhere, so that the text stands once

- `dev/governance/dimensions/D11.md`, end of "## Output": delete the sentence "Severity: `critical` — a merge to `main` can happen ... `low` — hygiene." Put: "Severity: `COMMON.md` step 7, its D11 and D13 sentence."
- `dev/governance/dimensions/D13.md`: delete the paragraph under "## Severity" ("`high` — a measured cost exceeds ... its own metric."). Put: "`COMMON.md` step 7, its D11 and D13 sentence."
- `dev/governance/roles/verifier.md`, step 3, last clause: "is the severity earned by consequence." becomes "do effect and reach, read from `COMMON.md` step 7, give this severity." Step 5: "`weaken` (with the severity you would give and why)" becomes "`weaken` (with the effect, the reach and the severity they give)".
- `dev/governance/roles/judge.md`, step 6, add at the end: "Set effect and reach by `COMMON.md` step 7 from your own number; the severity is what its table gives, and a severity that differs from the table is refused."
- `dev/audit/config/finding.schema.json`, beside `severity` (its enum stays): `"effect": {"enum": ["harm", "large", "noticeable", "none", "process"]}`, `"reach": {"enum": ["wide", "some", "rare", "n/a"]}`, `"effect_size": {"type": "string", "description": "The measured size with its unit, or: size not measured"}`. All three join `required` from round 14; older reports stay valid under their own round. `process` and `n/a` are for D11 and D13 only.
- The same three fields go into the copies of the schema and the vote format in `.claude/workflows/audit-find.js` (`FINDING_REPORT`) and `.claude/workflows/audit-verify.js` (votes and verdicts). A small check can then compute the severity from effect and reach for product findings and refuse a mismatch.
- `dev/governance/decisions/0018-objective-function.md`: no edit; a search of it for "severity" found no definition.
- `dev/governance/dimensions/D14.md`: no edit; its stop rule ("no high or critical production finding") reads the new levels as they are.

## Before this can merge

- `COMMON.md` has 113 lines against a recorded cap of 115 in `dev/governance/config/policy_budgets.json` (the cap is filed under the path the file had before it moved). Replacing six lines by 25 adds 19, and the two deletions in D11 and D13 give back only about six elsewhere. So it needs either text removed from `COMMON.md` or a raise the owner confirms first. I did not run the budget check.
- `COMMON.md` wraps at about 80 characters; the 25 lines above are up to 133 wide. Wrapped at 80 they are about 40. The words are the same.
