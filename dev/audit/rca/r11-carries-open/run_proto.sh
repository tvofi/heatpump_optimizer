#!/usr/bin/env bash
# Run carry_forward_proto.py over the carries-open groups with pending carries
# at the roster tip. Usage: run_proto.sh <scratch dir> <repo root>
set -u
S=$1; R=$2
cd "$R" || exit 2
while read -r g pr c; do
  case $g in
    R11-CLOSEOUT-CLEANUP|R11-PRODUCT-TEXT-PINS|R11-OWNER-MODE-LEGS|R11-OWNER-STEP-KICK|R11-SELFTEST-SCOPE-P3|R11-RCA-CLASS-I1)
      python3 -I "$S/carry_forward_proto.py" "$S/roster.json" "$g" "$S/bodies/$pr.md" "$c"
      echo "rc=$? $g";;
  esac
done < "$S/groups_prs.txt"
