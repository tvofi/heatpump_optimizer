Fix review: merge 5bd87dff4a451ea9a44c6e889df093fd3ba688b3
bus-nonce: d9f5e4d6c7fee1a6ed0c4a20e88f78ac
Round: 3
Note: approval-required: policy PR (AGENTS.md, .github/CODEOWNERS, .github/workflows/governance.yml, .agents/, tools/policy/); merges only on the owner's approving GitHub review.
Note: body: "## Head" carries a stray SHA line e85febc9440a7ad2c55cce7b28c68c73ea0ccf9e.
RESULT rules_sync.mjs --check: RULES-SYNC ok
RESULT tests/layout.py: layout self-test ok
RESULT git merge-tree --write-tree origin/main HEAD: exit 0
RESULT red checks: tests / nightly-status only (pre-existing baseline)
RESULT VERSION/manifest/notes heading: untouched
RESULT Round-2 refusal (carry): Forward-carry none; Round-2 bridge blocks resolved per body
Unverified: policy_lint.mjs (hung >5 min locally, killed); tests/entities.py (no homeassistant module in seat env); mutation proof not re-run, body's mutant_run figures are the fixer's (step 8).
