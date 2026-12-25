#!/bin/bash
# run_arm.sh <arm>: copy S/f (without .git) to S/arm/<arm>, apply the arm, write S/out/logs/<arm>.diff.
set -eu
S="$(cd "$(dirname "$0")/.." && pwd)"
arm="$1"
dest="$S/arm/$arm"
pkg=custom_components/heatpump_optimizer
rm -rf "$dest"
mkdir -p "$dest" "$S/out/logs"
tar -C "$S/f" --exclude=.git --exclude=__pycache__ -cf - . | tar -C "$dest" -xf -
PYTHONDONTWRITEBYTECODE=0 python3 "$S/out/arms.py" "$arm" "$dest"
find "$dest" -name __pycache__ -type d -exec rm -rf {} +
work="$(mktemp -d "$S/arm/.diff.XXXXXX")"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/a/custom_components" "$work/b/custom_components"
ln -s "$S/f/$pkg" "$work/a/$pkg"
ln -s "$dest/$pkg" "$work/b/$pkg"
(cd "$work" && diff -ru -x __pycache__ a/$pkg b/$pkg > "$S/out/logs/$arm.diff") || [ $? -eq 1 ]
