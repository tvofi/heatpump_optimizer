#!/bin/bash
cd LAB/ha; . ../pw/env.sh; V=$1; P=$2
echo "== restarts"; python3 edit_entry.py cfg-$V/.storage/core.config_entries 0 tick; ./again.sh $V $P
echo "== first setup, unticked, and a dashboard made in the same visit"; ./try.sh $V $P $V-nopage nopage; grep '"failed\|closing\|"panel\|dashboard\|made' -A3 lab-$V-nopage.out | grep -v "dashboardsBefore\|refused\|pagePath" | cut -c1-420
echo "ALL $V $(date -u +%T)"
