#!/bin/bash
# wait_for.sh <file>: up to 110 s for <file> to exist; prints DONE or WAITING
for _ in $(seq 1 22); do [ -e "$1" ] && { echo "DONE $1"; exit 0; }; sleep 5; done
echo "WAITING $1 $(date -u +%T)"
