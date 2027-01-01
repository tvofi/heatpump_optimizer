#!/bin/sh
# runs a command unchanged and keeps a copy of its stdout and stderr under work/d7/
name=$1; shift
"$@" 2>"$HOME/work/d7/$name.err" | tee "$HOME/work/d7/$name.out"
