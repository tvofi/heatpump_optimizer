#!/bin/bash
# gen_probe.sh TREE -- pre-edit.sh exit code (end to end, stdin JSON) for one file of each set rules_sync.mjs generates.
T=$(realpath "$1"); cd "$T"
for f in .claude/rules/gate-scoping.md .cursor/rules/gate-scoping.mdc .agents/skills/steward/SKILL.md .agents/hooks.json dev/governance/rules/gate-scoping.md; do
  printf '{"tool_name":"Edit","tool_input":{"file_path":"%s/%s"}}' "$T" "$f" | CLAUDE_PROJECT_DIR="$T" bash .claude/hooks/pre-edit.sh >/dev/null 2>&1; printf '%s rc=%s\n' "$f" $?
done
