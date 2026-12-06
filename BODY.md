Dependabot pip group bump in /tests (16 updates) with habluetooth held at 7.1.3 in tests/requirements-typing.txt. habluetooth 7.2.2 publishes only an sdist on PyPI (no cp314 manylinux wheel), so the typing job's hash-locked install builds it from source and fails closed on its unpinned build requirements. 7.1.3 is main's pin, ships a cp314 manylinux wheel and declares the same requires_dist as 7.2.2, so the rest of the lock stays a valid resolution. Its block is restored byte-for-byte from origin/main; the other 15 bumps are unchanged. tests/requirements-coverage.txt is untouched (it pins no habluetooth).

Alternatives not taken: hashing habluetooth's build requirements in tests/requirements-build.txt would build a Cython extension from source on every typing run and widen the diff beyond the two locks; a `dependabot.yml` ignore would be a `.github/` change that a Dependabot pull request may not carry (dependabot_contract.mjs), and would hold the package after a wheel appears.

## Head

c5678b8229d61c07537dd589b502b041f528c4ce (bot head 12668d424d551d2ee573844577fe421f8b43c4b0 plus one commit). Measured against origin/main 0718b3c629e8df7da8167fb20d604ccd7ca593e5, 2026-12-06 UTC; `git merge-tree --write-tree origin/main HEAD` reports no conflict.

## Mutation proof

The fix's revert is the bot head. CI's install line (`python3 -m venv .venv-typing && .venv-typing/bin/python -m pip install --require-hashes --no-deps --build-constraint tests/requirements-build.txt -r tests/requirements-typing.txt`, Python 3.14.7, pip 26.2.1, Linux x86_64) on the lock at 12668d42: exit 1, `ERROR: In --require-hashes mode, all requirements must have their versions pinned with ==` then `ERROR: Failed to build 'habluetooth' when installing build dependencies for habluetooth`. The same line on the lock at c5678b82: exit 0, installs habluetooth-7.1.3 from its cp314 wheel and homeassistant-2026.12.0.

## Null control

At c5678b82 the typing job's next step, `.venv-typing/bin/python tests/typing_ruler.py --mypy` run by the venv installed above: exit 0, `ALL 9 typing-ruler checks PASSED`, mypy 2.4.1 and homeassistant-stubs 2026.9.3 as recorded. Scoped gate (`tests/closure.py select`): `MODE: SCOPED -- 2 script(s) run`; `tests/typing_ruler.py` exit 0 (12 source checks), `tests/entities.py` exit 0 (`ALL 2896 ENTITY CHECKS PASSED`); `tests/structure.py` passed.

## Figures

none

## Red checks

- tests / typing: red at the bot head 12668d42 on the install step quoted under Mutation proof; repaired by c5678b82. Cheaper detector: none for a bot head; Dependabot rewrites the lock without running pip, and the first run of the hash-locked install is this job. Carry: dismissed: bot-authored head, the gate is the first detector

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
