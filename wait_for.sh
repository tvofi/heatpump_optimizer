#!/bin/bash
# wait_for.sh <file>: up to 270 s for <file> to exist; prints DONE or WAITING. Call it with your tool's timeout at 295000 ms.
end=$(( $(date +%s) + 270 ))
while [ "$(date +%s)" -lt "$end" ]; do [ -e "$1" ] && { echo "DONE $1"; exit 0; }; sleep 5; done
echo "WAITING $1 $(date -u +%T)"
