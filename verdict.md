Fix review: merge 519e4a06fd007c92a10cb3c2b0c7d8459a03be6b

Round 1. Read at 711a6b59b8ce89b7348d5ad0addf336e883a4b08 and at the head 519e4a06fd007c92a10cb3c2b0c7d8459a03be6b, whose tree is identical to it. Merge base 6df3e8c1f8f201efe03a0ff954c7e231290290c3.

**CodeQL is RED at this head, and that red is not a reading of this change.** No new head can clear it by editing the line. Read note 1 before cutting one.

Notes

1. Note: codeql-stand-in: the `CodeQL` check fails at 519e4a06fd007c92a10cb3c2b0c7d8459a03be6b with alert `py/jinja2/autoescape-false`, but the python leg did not analyse the pull request.
   - Its log prints `codeql scope for python: skip` and `stand-in is analysis 2472253949 at the base commit`: it uploaded main's own SARIF (`tools/pr/codeql_scope.py stand-in`, by design for a tests-only diff).
   - The annotation spans line 14955 columns 15-23. That is exactly main's 8-character `_BpEnv()`; at this head the call is `_BpEnv(autoescape=True)`. The upload also warns that the fingerprint for that line is inconsistent.
   - 20caafb0 was voided on the same artefact: its python leg was skipped too (stand-in analysis 2471822573), with the same columns. So `select_autoescape(...)` was never analysed either.
   - Unverified: that a real analysis clears the alert at this head. No CodeQL run has read it, and the code-scanning API answers 403 to this seat. The python leg runs in full only on a push to main that is not light (`codeql.yml` header), and that is where alert 85 can close. A tests-only merge is itself light, so expect the alert to stay open until the next such push.
   - `CodeQL` is neither the ruleset's required check (`gate` only) nor in the `merge_train.py owed-reds` set.
   Carry: dismissed: the stand-in is codeql_scope.py's documented behaviour, and the alert is main's until main's next full analysis
2. Note: stale-body: two sentences rest on that artefact: "CodeQL still reported the alert" of the first version, and "Whether the alert closes is shown by the CodeQL run on this head". The run cannot show it.
   Carry: dismissed: wording of this pull request's own body, for its author at merge
3. Note: inherited-red: `tests / fast (3.14, 2/4)` was red on 20caafb0 from `tests/class_ratchet.py` (N-swallowed-failure 56 above its recorded 54). It fails identically at the merge base and at 711a6b59, so this change did not introduce it.
   Carry: #3784

pending-ci: gate (not reported at this head when read)

RESULT diff: one code line, tests/entities.py:14955, `_BpEnv()` to `_BpEnv(autoescape=True)` plus its comment; the only other path is the delivery row. No production, VERSION, notes, golden or claim file.
RESULT renders: 9 of 9 byte-identical, merge base against head, jinja2 3.1.6
RESULT planted value: `a < b` renders `a < b` at the base and `a &lt; b` at the head
RESULT comment: true for the values; none passed to the 9 renders holds &, <, > or a quote. That Home Assistant does not escape was not measured here.
RESULT block checks: both render checks pass at both ends
RESULT merge-tree: clean against origin/main
RESULT mutation proof: not applicable, no production line moves. Class: one seam, the only jinja2 Environment( call grep finds in tests/ and tools/ python apart from the NativeEnvironment in tests/manual_plan.py, which CodeQL has not flagged on this pull request.

Harness: ev/block_probe.py, built by this reviewer, not a finder's. It executes the unmodified tests/entities.py through the end of the jinja2 block. The remainder of that script was not run to its end here; CI's `fast` legs cover it.
Not signed: the orchestrator sent STOP for this head, so there is no nonce.
