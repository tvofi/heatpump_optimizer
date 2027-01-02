# Tool facts with two owners that fit no live group (for the round-end triage)

- Closed stages: `sweep_gantt.py:53` has two of the five in `roster_lib.CLOSED_STAGES`; a deferred group can be shown as idle. Import the name.
- Last allowed attempt of a run: 45 in `tools/ci/gate.py:81` and `tools/ci/sweep.py:112`. Sweep already imports gate; use its value.
- Languages of the code scan: `codeql.yml:186-188` and `codeql_scope.py:76`. One check that compares them.
- Headings of a pull request text: `policy_lint.mjs:7274`, typed again in `record_row.py`, `selftest_absorb.py` and `ha_typing_bump.py`. One check that runs the three texts against the rule.
- Shell words: `figure_lint.mjs:168` and `:277`, again in `figure_census.mjs:42` and `:44`. Export them from one.

The list of seams in `features_freeze.py` and the recording `selftest_closures.json` are in proposal P-R13-MODULE-LISTS already and are not repeated here.
