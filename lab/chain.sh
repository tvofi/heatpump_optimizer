#!/bin/bash
# chain.sh <old|new> <port>: everything, from a clean Home Assistant
cd LAB/ha; . ../pw/env.sh; V=$1; P=$2
echo "== first setup, ticked"; ./try.sh $V $P $V-page page; grep '"failed\|secondsTo\|clicksFrom\|dashboardsAfter' lab-$V-page.out | cut -c1-200; grep -A18 lastPageShape lab-$V-page.out | tr -d ' \n' | cut -c1-130; echo
echo "== the page in use"; timeout 260 node page.mjs $P tok-$V.json $V > page-$V.out 2>&1 < /dev/null; python3 -c "import json;d=json.load(open('page-$V.out'));d.pop('words',None);print(json.dumps(d))" 2>&1 | tail -1 | cut -c1-2600
echo "== guest, two homes, settings"; ./rest.sh $V $P
echo "== restarts"; ./again.sh $V $P
echo "== first setup, unticked, and a dashboard made in the same visit"; ./try.sh $V $P $V-nopage nopage; grep '"failed\|closing\|"panel\|dashboard\|made' -A3 lab-$V-nopage.out | grep -v "dashboardsBefore\|refused\|pagePath" | cut -c1-420
kill $(cat $V.pid); echo "ALL $V $(date -u +%T)"
