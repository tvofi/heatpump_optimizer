Replaces Dependabot #4142 (the pip group bump in `/tests`): its `tests / typing` install refused habluetooth 7.2.2, which PyPI publishes as an sdist only, so `pip install --require-hashes` built it and refused its unpinned build requirements. This head keeps every bump of the group and holds habluetooth at 7.1.3, whose block is restored byte for byte from the merge base; 7.1.3 ships a cp314 manylinux x86_64 wheel. mypy executes no package in the lock, so the hold changes no measured number; the ruler passes on the installed venv.

Alternatives and why each lost: hashing habluetooth 7.2.2's build requirements into `tests/requirements-build.txt` makes the typing lane compile a Cython extension it never executes, and widens a build-constraint file whose header lists the one sdist it tolerates (PyRIC); a Dependabot `ignore` on 7.2.2 would also block a later 7.2.2 wheel upload, and the repository's `ignore` holds only the two census pins.

## Head

c6e95eefb617abb6845ac4b111cd8ea8fa14dedb (parent 12668d424d551d2ee573844577fe421f8b43c4b0, the Dependabot head; merge base c6e70c0b9ca71d907797db0bc0810bc0f5a48e22).

## Mutation proof

The fix is one block in a lock file, so the mutant is by hand: revert the habluetooth block to the Dependabot head's `habluetooth==7.2.2` (the head 12668d42 itself) and run CI's install line, `python3.14 -m venv V && V/bin/python -m pip install --require-hashes --no-deps --build-constraint tests/requirements-build.txt -r tests/requirements-typing.txt`. At 12668d42 it exits 1 with `ERROR: Failed to build 'habluetooth' when installing build dependencies for habluetooth` and `In --require-hashes mode, all requirements must have their versions pinned with ==`; at c6e95eef it exits 0.

## Null control

The merge base's lock (habluetooth 7.1.3, the group unbumped) installs with the same line, exit 0, and the bot head fails it, so the install line separates the two states. `pip check` on the merge base's venv lists 14 pin disagreements and on this head's 12; every one is a `--no-deps` override of a package mypy does not execute, and none names habluetooth at either end.

## Figures

- CI's typing install line (above) at 12668d42: exit 1; at c6e95eef: exit 0; at the merge base: exit 0.
- `V/bin/python tests/typing_ruler.py --mypy` on the c6e95eef venv: `ALL 9 typing-ruler checks PASSED`, exit 0.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out` (tests/entities.py, tests/typing_ruler.py), both run at c6e95eef with `PYTHONPATH=tests/hastub`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at c6e95eef: `ALL 2896 ENTITY CHECKS PASSED`, exit 0; `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- tests / typing: red at the Dependabot head 12668d42 on the habluetooth 7.2.2 sdist build; repaired here. Cheaper detector: none exists in-tree that would run before Dependabot opens its pull request; the earliest is this lane on that pull request, whose cost is the one CI run that caught it. Recorded finding, nothing built.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
