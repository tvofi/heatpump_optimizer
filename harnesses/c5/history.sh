#!/usr/bin/env bash
# C4 on tests/features_model.py's two-zone learner span; :3744 is the null control.
ROOT="${1:-.}"
H="$(cd "$(dirname "$0")" && pwd)"
python3 -I "$H/history.py" "$ROOT" tests/features_model.py:3845 tests/features_model.py:3744
