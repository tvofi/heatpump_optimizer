#!/bin/bash
# typing venvs: typ-clean = tests/requirements-typing.txt as CI installs it (--require-hashes --no-deps);
# typ-stubs = the same packages (hard links) plus homeassistant-stubs 2026.9.3.   Run: bash mk_typing_env.sh
set -e
T=$HOME/audit-r13-baseline; PY=$HOME/venv-ci/bin/python3; W=$HOME/work
rm -rf $W/typ-clean $W/typ-stubs   # this script's own earlier output
$PY -m venv $W/typ-clean
$W/typ-clean/bin/pip -q install --disable-pip-version-check --require-hashes --no-deps -r $T/tests/requirements-typing.txt
$PY -m venv $W/typ-stubs
S=lib/python3.14/site-packages
cp -rlf $W/typ-clean/$S/. $W/typ-stubs/$S/
$W/typ-stubs/bin/python3 -m pip -q install --disable-pip-version-check --no-deps homeassistant-stubs==2026.9.3
for v in typ-clean typ-stubs; do echo "== $v"; $W/$v/bin/python3 -m pip list --disable-pip-version-check | grep -iE '^(mypy|homeassistant|voluptuous|probatio|numpy|scipy|.*stubs)'; done
echo ENV-READY
