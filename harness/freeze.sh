#!/bin/bash
# freeze.sh <repo>: cloud-setup.sh:76 given a hash (as the note's table asks), the profile written by one session and read by another
set -u; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
h() { s=${1#cse_}; printf %s "${s#session_}" | sha256sum | cut -c1-12; }
git -C "$1" show origin/main:tools/audit/seat/cloud-setup.sh > "$W/c.sh"
CORETYPE=Haswell; SEAT_EMAIL=m@m; eval "$(sed -n '/^write_profile() {/,/^}/p' "$W/c.sh")"
SEAT_NAME="hpo-fixer $(h cse_setup)"; write_profile "$W/p" /opt/x
run() { env -i PATH=/usr/bin:/bin "$@" bash -c '. "$0"; echo "$GIT_AUTHOR_NAME"' "$W/p"; }
echo "setup session   $(h cse_setup)"; echo "later session   $(h cse_later)"
echo "profile gives the later session: $(run CLAUDE_CODE_REMOTE_SESSION_ID=cse_later)"
echo "with the name already in the environment: $(run CLAUDE_CODE_REMOTE_SESSION_ID=cse_later GIT_AUTHOR_NAME=hpo-fixer)"
