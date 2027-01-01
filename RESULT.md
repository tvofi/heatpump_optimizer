Fix done: 5841b72fa83b9918f6a8022e119c73ecd5118146

R13-SEVERITY-TEXT, code on refs/heads/handoff-wip/r13-severity-text at that head, base 4989674191b5. BODY.md and TITLE.txt beside this file.

Source of the wording: DEFINITION.md on probe/pre-t-study-r13-severity (1f0284159f). The roster entry and ADR-R13-017 name the approval but do not carry the text. The definition's words are unchanged (checked by whitespace-normalised containment).

Done: COMMON.md step 7; D11, D13 pointers; verifier.md steps 3 and 5; judge.md step 6; D14 stop rule (at most 10 medium); RCA-R13-2's levels in D1, D2, D4, D12, D16.

Not done, named: effect, reach and effect_size in dev/audit/config/finding.schema.json, audit-find.js (FINDING_REPORT), audit-verify.js (votes, verdicts), and the computing check. Listed in DEFINITION.md's edits, not in the group's files. They need a stage before round 14's finders.

Carry: RCA text shortened to fit caps: D4 reads "a sentence's limit where raised"; D16 "a plan published past its first quarter, or under the shortest run left".

Caps: no raise. COMMON.md, judge.md, D1, D4, D12, D16 prose shortened to pay; the reviewer should read the COMMON.md diff whole.

Checks, scoped (PREPR_SKIP_CODE=1, PREPR_SKIP_CLOSURES=1): prepr.sh rc=0; structure.py, closure.py no-copies, doc_claims.py, GATE_SCOPE=auto gate rc=0; mutation_table --scope changed: no production line, nothing to pin; policy_lint 0 errors; archscore dS +0.0000 NULL. check scopes passed, so scopes.json is untouched. Red history not read in this box. No finders' harness and no fitness key for this group. probe_once.py: red at base, green at head, red again with D14's clause removed.

Helpers: none. No pull request, no comment, no push to plan/r13 or the roster.
