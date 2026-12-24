== PR #4901 head=8c77f81776c73e4e691c724f8c47dd1860629613
worktree rc=0
merge-main rc=0
== changed files vs merge base
dev/programme/delivery/4779.md
dev/programme/delivery/4782.md
dev/programme/delivery/4851.md
dev/programme/delivery/4883.md
dev/programme/delivery/4884.md
dev/programme/delivery/4886.md
dev/programme/delivery/4889.md
dev/programme/delivery/4890.md
dev/programme/delivery/4891.md
dev/programme/delivery/4893.md
dev/programme/delivery/4894.md
dev/programme/delivery/4895.md
dev/programme/delivery/4900.md
dev/programme/delivery/4901.md
== env_drift merge driver
MERGE-CLAIM: already-installed
rc=0
== gate (GATE_SCOPE=auto, base origin/main)
gate rc=1
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
== policy_lint

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 0 error(s) across 58 policy file(s)

FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/
rc=0
== brief_lint

== .claude/workflows/wave-3l-groups.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1067.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1295.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1300.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1308.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1320.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1330.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1336.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1395.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1398.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1412.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1454.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1459.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1463.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1617.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1644.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-1645.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1646.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1647.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1648.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1649.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1651.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1652.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1653.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1654.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1655.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1659.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1660.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1668.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1686.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1743.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1747.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1757.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1776.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-1791.json ==
  -- 0 error(s), 0 warning(s)

== .claude/workflows/carry-1921.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-3529.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-3885.json ==
  -- 0 error(s), 0 warning(s)

== dev/programme/carries/carry-4239.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-681.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-752.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-932.json ==
  -- 0 error(s), 0 warning(s)

== dev/archive/carries/carry-962.json ==
  -- 0 error(s), 0 warning(s)

== dev/audit/README.md ==
  -- 0 error(s), 0 warning(s)

CARRY: 42 carry file(s) (dev/programme/carries/carry-<issue>.json)

TOTAL: 0 error(s) across 43 file(s)

== tools/policy/fixtures/wave-1b-931dffe.json ==
  ERROR   [W1-G2] counts: states 22 for metrics in tests/structure_budgets.json; derived 21. Derive the count, do not carry one. (brief line 5)
  ERROR   [W1-G11] path: tools/audit/round2/D3/verify3-assertions.patch: not in the tree, and no tag SHA is cited alongside it
  ERROR   [W1-G5] path: tools/audit/round2/HARNESSES.md: not in the tree, and not present at its cited tag ref(s) [c398fc8, de668be, 757e164, audit-round2-evidence]
  ERROR   [W1-G5] path: HARNESSES.md: not in the tree, and not present at its cited tag ref(s) [c398fc8, de668be, 757e164, audit-round2-evidence]
  WARNING [W1-G5] path:line: tools/audit/README.md:244-255: no anchor text extracted near the citation; line range only
  WARNING [W1-G5] path:line: tests/stress.py:1024: no anchor text extracted near the citation; line range only
  ERROR   [W1-G6] path:line: optimizer.py:366-373: '_multi_start_minimize' not found near custom_components/heatpump_optimizer/optimizer.py:366-373; found at 12 places instead (lines 263, 269, 1629, 1663, 1680, ...), so the pin is ambiguous
  ERROR   [W1-G8] metric: 'methods 255 <= 255' cites a literal value for dead_methods; #411 rule 4: a fixer must re-measure at their own merge base, a literal is always an error
  ERROR   [W1-G8] metric: 'attrs 176 <= 176' cites a literal value for coordinator_attrs; #411 rule 4: a fixer must re-measure at their own merge base, a literal is always an error
  ERROR   [W1-G13] path: tools/audit/round2/D4/card_geometry.mjs: not in the tree, and not present at its cited tag ref(s) [291ae76, 2385df6]
  WARNING [W1-G14] path:line: tests/entities.py:6042-6062: 'does not run ahead' moved from tests/entities.py:6042-6062 to line 27190-27210, its one place in the file; re-pin with `brief_lint.mjs --repin`
  ERROR   [W1-G14] version: VERSION 6.3.9 cited; live VERSION is 11.0.5
  WARNING [W1-G15] path:line: env_drift.py:934-948: no anchor text extracted near the citation; line range only
  ERROR   [W1-G9] path: model_sanity.py: not in the tree, and no tag SHA is cited alongside it
  ERROR   [W1-G9] path:line (anchored): thermal_model.wood_share:1152 (custom_components/heatpump_optimizer/thermal_model.py): none of [break] found near custom_components/heatpump_optimizer/thermal_model.py:1152, or anywhere else in the file
  ERROR   [W1-G9] symbol: 'wood_share_vec_parity': not found in the tracked tree (no tag cited either)
  -- 12 error(s), 4 warning(s)

FIXTURE ok: 12 error(s) pin the 931dffe acceptance (9 required)

== tools/policy/fixtures/shape-defects.json ==
  ERROR   [(index 0)] shape: group entry is not an object
  ERROR   [(index 1)] shape: `group` is missing or is not a non-empty string
  ERROR   [no-brief] shape: `brief` is missing or is not a non-empty string, so no citation in it can be checked
  ERROR   [no-resume] shape: `resume` is missing or is not an object; the lane cannot be picked up cold without one
  ERROR   [no-stage] shape: `resume.stage` is missing or is not a non-empty string
  ERROR   [after-not-array] shape: `after` is present but is not an array
  ERROR   [gates-not-bool] shape: `gates_finders` is present but is not true or false
  ERROR   [twin] shape: duplicate group id; an `after` edge and a resume both become ambiguous
  ERROR   [edge-probe] after: after: 'no-such-group' names no group in this file
  ERROR   [no-resume] path: tests/no_such_probe_file.py: not in the tree, and no tag SHA is cited alongside it
  -- 10 error(s), 0 warning(s)

FIXTURE ok: 10 error(s) pin the shape-defects acceptance (10 required)

== tools/policy/fixtures/count-drift.json ==
  ERROR   [stale-count] counts: states 999 for metrics in tests/structure_budgets.json; derived 21. Derive the count, do not carry one. (brief line 1)
  -- 1 error(s), 0 warning(s)

COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief

GUARD ok: an unexpected throw is reported as that roster's own error

EXCLUDE ok: 1 symbol-search exclusion(s), each naming a prefix the tree has, none of the load-bearing ones dropped

LOCATE ok: tools/audit/briefs/COMMON.md is read there beside a copy at dev/governance/roles/COMMON.md; a moved file and a directory resolve to the new path

ISSUELESS ok: a live group with no issue warns; one with an issue, a done group and another schema do not

ROSTER ok: rosterIssues indexes one int and two numeric-string issues by value, nothing for a non-numeric one, nothing a done group alone covers, and the live group where a done one also covers

== tools/policy/fixtures/carry-990001.json ==
  -- 0 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990002.json ==
  ERROR   [carry-990002.json] carry: `issue` is 990009 but the filename says 990002; a seat looking for its own stage opens the filename
  ERROR   [carry-990002.json] carry: `stage` is missing or is not a non-empty string; the issue number alone does not say what the stage is
  ERROR   [carry-990002.json] carry: carry 0: `from` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `control` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `remeasure` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `effect` is "worth knowing", not one of narrows/invalidates/removes. The rule carries a finding on those three effects and refuses a threshold of importance; free text here is that threshold.
  ERROR   [carry-990002.json] carry: carry 1: `brief` is missing or is not a non-empty string
  ERROR   [carry-990002.json carry 0] path: tests/no_such_carry_probe.py: not in the tree, and no tag SHA is cited alongside it
  -- 8 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990003.json ==
  ERROR   [carry-990003.json] carry: `carries` is empty; a destination that exists and holds nothing reads exactly like a carry that was never written
  -- 1 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990004.json ==
  ERROR   [carry-990004.json] carry: issue 990004 already has a live roster group (wave-probe-groups.json PROBE-G1), whose `brief` is that stage's destination. Two destinations is the failure this file replaces: carry it to the group instead.
  -- 1 error(s), 0 warning(s)

CARRY ok: 10 error(s) pin the carry acceptance across three malformed fixtures, and the correct one produces no finding of any severity

CONTROL ok: a carry control with no path, or an unresolvable one, is refused; one naming an existing harness is not; the legacy files are left out

LEGACY-CONTROL ok: the default roster refuses a live-group collision and accepts an uncovered carry; the legacy set is within its cap and each member still needs the exemption

LEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, so is one held only by a stale path:line citation, one that needs the exemption otherwise is not, and the vacuous check is told apart

TREEREV ok: treeListing lists the named revision (adds and deletes), differs from the checkout, and throws on an unresolvable one

PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments and the null fixture lints clean

REPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin in place is untouched
rc=0
== closure no-copies
closure: no test file defines a symbol production also defines
rc=0
head=8c77f81776c73e4e691c724f8c47dd1860629613
target=8c77f81776c73e4e691c724f8c47dd1860629613
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=dd840e5bb1d47669e99da43d0fc7b0c5689b01cd
VERDICT: FAIL
