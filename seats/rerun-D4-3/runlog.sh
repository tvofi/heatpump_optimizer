#!/bin/sh
# runs a command unchanged and keeps a copy of its stdout and stderr under work/
name=$1; shift
export HPO_PLANDATA="${TMPDIR:-/tmp}/hpo-d4/plan.json"
"$@" 2>"$HOME/work/$name.err" | tee "$HOME/work/$name.out"
