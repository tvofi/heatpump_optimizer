#!/bin/sh
# runs a command unchanged and keeps a copy of its stdout and stderr under work/d6/
name=$1; shift
"$@" 2>"$HOME/work/d6/$name.err" | tee "$HOME/work/d6/$name.out"
