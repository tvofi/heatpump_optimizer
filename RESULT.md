VERDICT: INCOMPLETE

head=288372e6d031e50dd937cf6cffcc929be2e08acd
base=origin/main at bb113e71a625d0147772f1ef50977e09192b802e (set by update-ref, no fetch after)
main=bb113e71a625d0147772f1ef50977e09192b802e
tree=cd664a75980c063837c8c495be74234973dedb1b
python (typing venv): not set up
numpy (ci venv): not set up

Planned commands, each with its rc or NOT RUN:
- setup-typing: rc=0
- setup-ci: rc=NOT RUN
- typing: rc=NOT RUN
- mutation: rc=NOT RUN
- ratchet: rc=NOT RUN
- ratchet-selftest: rc=NOT RUN

Commands as run (tests.yml's flags and environment):
- setup-typing: venv-typing pip install --require-hashes --no-deps --build-constraint tests/requirements-build.txt -r tests/requirements-typing.txt
- setup-ci: venv-ci pip install --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt (python 3.13)
- typing: venv-typing/bin/python tests/typing_ruler.py --mypy --emit typing-census.json (no PYTHONPATH, as tests.yml)
- mutation: PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120 (no fetch step; origin/main set above)
- ratchet: PYTHONPATH=tests/hastub python3 tests/ci_ratchet.py (no arguments, as the brief names it)
- ratchet-selftest: python3 -I tests/ci_ratchet.py --self-test
