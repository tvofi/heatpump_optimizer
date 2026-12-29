PR: #4991
Head: 74a2bb2d62cc398e3ad9bbec912da2aafb787333
Main: 369dd17db793c0fd31fdb35d69599273eddd303d
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests
Selftest-Status: PASS
Selftest-Checks: closure-selftest, closure-no-copies, typing-ruler
Golden-Ref: 369dd17db793c0fd31fdb35d69599273eddd303d
Carried-From: 658f404593dcd600c066de98cd1bb71891fe23b7 (5602ae5b1bf501e7237c6d03f5967bcc702656cd)

# CI Receipt: `5602ae5b1bf501e7237c6d03f5967bcc702656cd`

- Ref: `origin/handoff/r12-hotfix-ha-2026-12-4` (`5602ae5b1bf501e7237c6d03f5967bcc702656cd`)
- Base: `origin/main` (`0acbac62c2934f71fe4659e17982054f3913811e`)
- Diff: `tests/requirements-typing.txt` (`+3/-3`, 1 file)
- Environment: detached worktree on CI host (Linux, Python CI venv)

## Results

| check | rc | summary |
|---|---:|---|
| PyPI sha256 verification (wheel + sdist) | 0 | `PYPI_HASH_CHECK=PASS` |
| `tests/typing_ruler.py --stable-ha 2026.12.4` | 0 | `ok   the typing lock pins homeassistant 2026.12.4; the stable image runs 2026.12.4` |
| `tests/closure.py selftest` | 0 | `ALL 137 closure shrink pins PASSED` |
| `tests/closure.py no-copies` | 0 | passed |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` |
| `tests/env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `MUTATION TABLE PASSED (empty scope)` |
