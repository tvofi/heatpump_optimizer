#!/bin/bash
git -C "$W" merge -q --no-edit origin/main
bash tools/pr/app_push.sh o/r "$W" "$BR" "$B"
