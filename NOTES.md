# Notes for the judge, pass 1 (facts met while the findings were verified; none is a verdict)

Same fault or overlap, as the verifiers saw it (your dedup decides, with a number):
- D1: s3-77 and s3-86; s3-71 and s3-72 (same malformed body); s2-03 and s2-73; s1-01 and s1-73.
- D2: s2-01 and s2-76; the fix of s2-78 changes an existing test.
- D4: s2-07 and s2-72; s2-08 and s2-71 (in part); s3-09 and s3-74; s3-07 is the large end of s3-73; s3-71 and s3-72 share a cause on other elements.
- D7: s4-01 and s4-73; s4-04 and s4-75; s4-02 and s4-77 (s4-72 touches s4-02).
- D8: s1-04 and s1-71; s2-01, s2-73 and s2-74 (same cells); s3-02 and s3-78; s3-77 overlaps s3-01.
- D9: s1-01 and s1-73; s1-02 and s1-71; s1-03 and s1-72; most of s1-04's and s1-77's cost is s1-02's; s3-71 and s3-02.
- D0 to D17 come from two finders per area, the first numbering from 01, the twin from 71: look for twins first. D5, D6, D11 and D13 had one finder per area.

Faults already repaired on main after the baseline, or in repair: issues #5064 (set-point climb), #5065 and #5079 (late-quarter heating; hot water refused in the running quarter), #5066, #5067, #5070. You judge the baseline tree all the same. Name the issue in `note` when a finding is the same fault.

Measuring:
- Layout and contrast figures of D4-s3 come from a DOM rig, not a browser: take 03, 71 and 72 in a browser if this box has one, else say so.
- Host times of D9 are provisional: counts and ratios decide, not milliseconds.
- D9-s3-04 is the cause of main's red `tests / replay` (synthetic-dhw-only.json, cycle_cost).
- D16's test house sets the shortest runs to 0, which hides the fault of #5079.
- D12-s3: 11,580 items were executed by its own harness, which product_reads.py cannot witness.
- Coverage nobody reached: D10-s1 and D10-s3 M1 C1.
- D6: in s3, s4, s6, s9 and s11 a `true` row shows that the code was found, not that the sentence was tested.
- The votes S201 and S202 on D11-s2-01 and -02 are placeholders. The real ones come on refs/heads/handoff-wip/finder-r13-verify-D11-5; until then both are unresolved and yours to measure.

Leads without a number of their own (measure and add to a fitting finding's note, or leave as leads in JUDGE.md):
- docs/configuration.md:697 names a Modbus package file of tvofi/tuya_heat_pump that was removed 2026-12-04 (5df9cb7aed).
- The advisor's house-meter row can never exceed zero in production.
- A mutant that puts the heating text on the hot-water add button survives tests/card.mjs.
- dev/audit/harnesses/k1725_blas_kernel_gap.py fails with ValueError at line 149, and .github/workflows/kernel-points.yml runs it.
