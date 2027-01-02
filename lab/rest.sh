#!/bin/bash
# rest.sh <old|new> <port>: the guest, then everything that can happen to a home
cd LAB/ha; . ../pw/env.sh; echo "######## $1"
$1/bin/python guest.py $2 tok-$1.json tok-guest-$1.json 2>&1 | tail -2; timeout 60 node guest.mjs $2 tok-guest-$1.json 2>&1 | tail -1 | cut -c1-700
timeout 110 $1/bin/python life.py $2 tok-$1.json --keep 2>&1 | grep -v "^reload\|^options\|^disable\|^enable\|^remove" | cut -c1-260
