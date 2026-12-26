#!/bin/bash
# the second plant after the houses. 30 min: installs 363, 97, 119 (wood tank modelled) mixed, 363 layered, and the two other layouts mixed; 120 min: every pair
until [ -e $HOME/done-all ]; do sleep 5; done
go() { e=$1; shift; D=""; T=""; for x in "$@"; do T="$T $x/today1"; D="$D $x/r3xone@0.7 $x/r3one"; done
 bash ./plantjob.sh o-plant $e r4b "$D"; bash ./plantjob.sh o-plant $e main "$T"; }
go 2 mixed/d12-363 lay50/d12-363 mixed/d12-97 mixed/d12-119 mixed/field mixed/direct
go 8 mixed/d12-363 lay50/d12-363 mixed/d12-97 lay50/d12-97 mixed/d12-119 lay50/d12-119 mixed/field mixed/direct
touch $HOME/done-second
