#!/bin/bash
# Run from tree root: does each control go red when its mechanism is broken?
# RESULT <control>_rc_<arm>=<rc> (0 = control green).
sub() { python3 - "$1" "$2" "$3" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)>=1, a; open(p,'w').write(s.replace(a,b))
P
}
# rules_sync: every drift++ removed (check can never report drift)
node tools/policy/rules_sync.mjs --self-test >/dev/null 2>&1; echo "RESULT rules_sync_selftest_rc_baseline=$?"
sub tools/policy/rules_sync.mjs "    drift++" "    void 0"; sub tools/policy/rules_sync.mjs "drift += res.drifted" "drift += 0"
node tools/policy/rules_sync.mjs --self-test >/dev/null 2>&1; echo "RESULT rules_sync_selftest_rc_no_drift_count=$?"; git checkout -q -- tools/policy/rules_sync.mjs
# pre-edit hook: the wrapper's refusal exit 2 -> exit 0
bash .claude/hooks/pre-edit.sh --self-test >/dev/null 2>&1; echo "RESULT pre_edit_selftest_rc_baseline=$?"
sub .claude/hooks/pre-edit.sh "  printf 'pre-edit: %s\n' \"\$MSG\" >&2
  exit 2" "  printf 'pre-edit: %s\n' \"\$MSG\" >&2
  exit 0"
bash .claude/hooks/pre-edit.sh --self-test >/dev/null 2>&1; echo "RESULT pre_edit_selftest_rc_wrapper_exit0=$?"; git checkout -q -- .claude/hooks/pre-edit.sh
