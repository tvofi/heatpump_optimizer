VERDICT: PASS
head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
checkout=7a08674684147fe5b1b753b8e69ead27c5d09adb
main=dc1c212439
tree=aacb5b63f0fbe53a844e5638f08d3f54fc512072

## Planned commands
- fetch --unshallow --tags: rc=0
- fetch main + probe ref: rc=0
- checkout 7a08674684147fe5b1b753b8e69ead27c5d09adb: rc=0
- venv + tests/requirements-ci.txt: rc=0
- tools/audit/archscore/score.py --diff 5ed9b370868a46821a9514743b9999e13b70883c 5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: rc=0

## FAIL lines

## Last 40 lines of run.log
    | == fetch
    | head now: 7a08674684147fe5b1b753b8e69ead27c5d09adb
    | == venv
    | 
    | [notice] A new release of pip is available: 26.2.1 -> 26.3.1
    | [notice] To update, run: ~/jobwork/venv/bin/python3.14 -m pip install --upgrade pip
    | == archscore
    | Architecture score: dS +0.0018 IMPROVES
    |   coord_footprint 2470 -> 2467  +0.0018
    | score rc=0
    | ROW fetch --unshallow --tags: rc=0
    | ROW fetch main + probe ref: rc=0
    | ROW checkout 7a08674684147fe5b1b753b8e69ead27c5d09adb: rc=0
    | ROW venv + tests/requirements-ci.txt: rc=0
    | ROW tools/audit/archscore/score.py --diff 5ed9b370868a46821a9514743b9999e13b70883c 5f298b3f2dbd50efe0baae95f06e044ea5a18a7f: rc=0
    | == verdict PASS
    | DONE
