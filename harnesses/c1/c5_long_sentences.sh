#!/usr/bin/env bash
# C5 over chunk1's files: prose sentences over 40 words in D5 comment units.
# usage: bash c5_long_sentences.sh ROOT [--list]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$1" && pwd); shift
cd "$root"
python3 -I "$here/c5_long_sentences.py" "$root" "$@" $(cat "$here/chunk1_files.txt")
