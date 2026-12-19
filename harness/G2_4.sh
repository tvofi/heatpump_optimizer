#!/bin/bash
# Run from tree root. rules_sync.mjs --check against five perturbations; prints
# RESULT check_rc_<arm>=<rc>. Each arm is restored before the next.
arm() { local name="$1"; shift; eval "$@"; node tools/policy/rules_sync.mjs --check >/dev/null 2>&1; echo "RESULT check_rc_$name=$?"; git checkout -q -- . ; git clean -fdq .cursor .claude/rules .agents 2>/dev/null; }
arm baseline true
arm cursor_drift "echo x >> .cursor/rules/gate-scoping.mdc"
arm cursor_orphan "cp .cursor/rules/gate-scoping.mdc .cursor/rules/zz-orphan.mdc"
arm claude_drift "echo x >> .claude/rules/gate-scoping.md"
arm agents_drift "echo x >> .agents/skills/steward/SKILL.md"
arm agents_hooks_drift "test -f .agents/hooks.json && echo ' ' >> .agents/hooks.json"
arm claude_orphan "cp .claude/rules/gate-scoping.md .claude/rules/zz-orphan.md"
arm agents_rules_orphan "mkdir -p .agents/rules && echo x > .agents/rules/zz.md"
