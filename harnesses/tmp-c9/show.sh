#!/bin/bash
# show.sh LINE [after]
F=/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad/wt/tests/entities.py
a=${2:-25}; sed -n "$1,$(( $1 + a ))p" $F | cat -n | sed "s/^ *\([0-9]*\)/$(( $1 - 1 ))+\1/"
