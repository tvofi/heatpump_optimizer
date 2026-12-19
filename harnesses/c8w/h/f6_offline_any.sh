#!/bin/bash
# cloud_relay.sh.md: "--self-test grades each refusal ... offline". Count calls reaching the PATH gh.
d=$(mktemp -d); printf '#!/bin/sh\necho "$*" >> %s/log\nexit 1\n' "$d" > "$d/gh"; chmod +x "$d/gh"; : > "$d/log"
env PATH="$d:$PATH" HOME="$d/home" HPO_STATE_DIR="$d/state" bash "${1:-tools/audit/seat/cloud_relay.sh}" --self-test > "$d/out" 2>&1; rc=$?
echo "SELFTEST_RC=$rc GH_CALLS=$(wc -l < "$d/log" | tr -d ' ') $(tail -n 1 "$d/out")"; sort "$d/log" | cut -c1-50 | uniq -c | head -3; rm -rf "$d"
