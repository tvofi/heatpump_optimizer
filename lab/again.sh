#!/bin/bash
# again.sh <old|new> <port>: restart with no price at hand; with prices; as a home three weeks old; as one set up before the page existed
cd LAB/ha; V=$1; P=$2; echo "######## $V"
stop() { kill $(cat $V.pid) 2>/dev/null; for i in $(seq 1 40); do kill -0 $(cat $V.pid) 2>/dev/null || break; sleep 1; done; }
look() { ./up.sh $V $P keep; sleep 2; $V/bin/python facts.py $P tok-$V.json "$1" 2>&1 | tail -1 | cut -c1-400; }
stop; rm -rf cfg-$V/custom_components/heatpump_optimizer; cp -r ../base/custom_components/heatpump_optimizer cfg-$V/custom_components/
look "restarted"
stop; python3 edit_entry.py cfg-$V/.storage/core.config_entries 21 keep; look "three weeks old, page ticked"
stop; python3 edit_entry.py cfg-$V/.storage/core.config_entries 90 drop; look "set up before this version"
stop; python3 edit_entry.py cfg-$V/.storage/core.config_entries 0 tick; look "new again, ticked"
