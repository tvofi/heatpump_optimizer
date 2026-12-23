# ciproxy-4843-6f765279: scoped CI result for #4843's repair, merged with main

head=6f7652790259840bcea3311f67a7bfd1f61112f3
main=1f27f2b0443118814ff55182df7b4a5757674e08
merge=2c36308e42b9457f265d1522e8fd73c551a762ba
tree=5358d899e34ee3e6201dda50ee53a6f7ea0ad35b

Merge of origin/main into the detached head was clean (no conflict). Merge driver: already-installed.

## Commands and rc

| command | rc |
|---|---|
| git fetch -q --unshallow --tags origin | 0 |
| git fetch -q origin main refs/heads/handoff/r12-fix-4843 | 0 |
| git checkout --detach 6f7652790259840bcea3311f67a7bfd1f61112f3 | 0 |
| python3 tests/env_drift.py --install-merge-driver | 0 (already-installed) |
| git merge --no-edit origin/main | 0 |
| GATE_SCOPE=auto ./tests/run.sh | 1 |
| python3 tests/structure.py | 0 |
| node tools/policy/policy_lint.mjs | 0 |
| node tools/policy/brief_lint.mjs | 0 |
| python3 tests/closure.py no-copies | 0 |

Note: run.sh was run with its default GOLDEN_MODE (strict). The header of tests/run.sh says CI runs GOLDEN_MODE=drift; this run did not set it.

## FAIL lines

- gate.log:136  `[21:25:42] FAILED python3 tests/golden.py (264s)`
- gate.log:206  `[22:39:41] FAILED python3 tests/class_ratchet.py (61s)`
- gate.log:24069  `2 TEST SCRIPT(S) FAILED`

Other "Traceback" lines in gate.log (for example 489, 884, 1197) are inside passing self-test output, not run failures.

Scoped out of this gate (from gate.log): tests/ha_contract.py (no changed file in its closure).

VERDICT: FAIL
