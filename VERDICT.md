Fix review: merge 74a2bb2d62cc398e3ad9bbec912da2aafb787333
bus-nonce: f08a5d666beeb90e6b71e7fb7a4ade27

Round: hotfix `origin/handoff/r12-hotfix-ha-2026-12-4` (head `5602ae5b1bf501e7237c6d03f5967bcc702656cd`, `origin/main` `0acbac62c2934f71fe4659e17982054f3913811e`).

## Diff & PyPI hash verification

- `git diff --stat origin/main...HEAD`: `tests/requirements-typing.txt` ONLY (`+3/-3`, `homeassistant==2026.12.3 -> 2026.12.4`).
- `homeassistant-2026.12.4-py3-none-any.whl`: `sha256:6ae7df2b2a90bae19524e4b20333c69bc7823c8c89f63f9a9c76f37e4eaff586` (matches PyPI JSON API).
- `homeassistant-2026.12.4.tar.gz`: `sha256:6ed33630357e11c541640d67f3863630c590ed50b50cd96a99a0b43df4e5f435` (matches PyPI JSON API).

## Independent checks

- RESULT `tests/typing_ruler.py --stable-ha 2026.12.4`: rc=0 `ok   the typing lock pins homeassistant 2026.12.4; the stable image runs 2026.12.4`
- RESULT `tests/closure.py selftest`: rc=0 `ALL 137 closure shrink pins PASSED`
- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19640 <= 19640`, 0 raises)
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
- RESULT `tests/mutation_table.py --scope changed --base origin/main --max 0`: rc=0 `MUTATION TABLE PASSED (empty scope)`
