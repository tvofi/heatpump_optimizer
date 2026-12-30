#!/bin/sh
# Upgrade round trip v1120/v1135 -> now; one process at a time. Exit 1 on a loss the null does not share.
exec python3 -W ignore -B "$(dirname "$(readlink -f "$0")")/upgrade.py"
