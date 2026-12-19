#!/bin/bash
merge_main_with_drivers "$W" origin/main -q
bash tools/pr/app_push.sh --recarry o/r "$W" "$BR" "$B"
