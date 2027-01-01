#!/bin/bash
# then.sh PID JOBS WIDTH: start the next pool when PID has gone
while kill -0 "$1" 2>/dev/null; do sleep 5; done; exec bash $HOME/verify-D0-2/pool.sh "$2" "$3"
