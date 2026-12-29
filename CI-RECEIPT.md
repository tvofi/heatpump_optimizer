PR: #4992
Head: e82b54a87b17516068fd87113a8575d211bf7a4c
Main: 1206c588d5ce17be0e214abc47dbdc553c81fd21
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: typing-ruler, doc-claims, closure-no-copies, policy-lint, structure, guard-pins
Mutation-Check: mutation_table.py --base 1206c588d5ce17be0e214abc47dbdc553c81fd21 PASS
Golden-Ref: 1206c588d5ce17be0e214abc47dbdc553c81fd21
Carried-From: 1f26586a1676172455cc320cc24af50ba18e7b16 (f3a8cd8d8d48ab02e25f938cecf6c648dbd781a0)

# CI Receipt: `e82b54a87b17516068fd87113a8575d211bf7a4c`

Carried from `origin/probe/ci-platinum-f3a8cd8d` (`1f26586a1676172455cc320cc24af50ba18e7b16`, `ci.json` preserved in tree).
All required checks passed: `typing_ruler.py`, `doc_claims.py` (490/490), `closure.py no-copies`, `closure.orphan_files() == []`, `policy_lint.mjs` (0 errors), `structure.py`, `mutation_table.py --scope changed --max 0`, `guard_pins.py` (668/668), quality_scale=platinum (54/54 rules).
