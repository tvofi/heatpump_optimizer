#!/bin/sh
# D13.M1 and D13.M2's universe: every merged pull request of the window, one per line.
# Run from the export root:  sh dev/audit/rounds/round12/D13/s1/universe.sh
exec node dev/audit/rounds/round12/D13/s1/yield.mjs --list
