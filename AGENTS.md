# AGENTS.md

A harness that loads this file and not `CLAUDE.md` (ZCode, Codex, Antigravity)
is still inside this repository's policy: the index is `CLAUDE.md`, at the
root, and it binds this seat from the first action here. Read it before acting;
this file defers to it everywhere and states no policy of its own.

Load rules for a seat without `CLAUDE.md`: `.claude/rules/` is generated from
`dev/governance/rules/` and binds on `paths:`; roles are
`dev/governance/roles/*.md`, dimensions `dev/governance/dimensions/*.md`;
`.cursor/rules/*.mdc` and `.agents/` are generated via `rules_sync.mjs`, and a
hand edit of any generated copy is drift `--check` refuses.
