#!/usr/bin/env bash
# C5: comment units holding a sentence over 40 words (dashed section titles excluded).
ROOT="${1:-.}"
H="$(cd "$(dirname "$0")" && pwd)"
python3 -I "$H/longsent.py" "$ROOT" \
  tests/features_dhw.py:1:docstring tests/features_plan.py:5682:comment \
  tests/finite_boundary.py:1:docstring tests/finite_boundary.py:133:docstring \
  tests/finite_boundary.py:676:docstring tests/finite_boundary.py:897:docstring \
  tests/finite_boundary.py:945:docstring tests/finite_boundary.py:1070:docstring \
  tests/finite_boundary.py:1676:docstring tests/finite_boundary.py:1716:docstring \
  tests/finite_boundary.py:2947:docstring tests/finite_boundary.py:3119:docstring \
  tests/finite_boundary.py:1211:comment tests/finite_boundary.py:1889:comment \
  tests/finite_boundary.py:1989:comment tests/finite_boundary.py:3327:comment
