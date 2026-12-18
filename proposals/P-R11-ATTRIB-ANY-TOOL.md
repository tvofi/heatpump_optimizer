# P-R11-ATTRIB-ANY-TOOL — ref_privacy ATTRIBUTION reads only Claude's lines

Measured 2026-12-07: `ref_privacy.py guard --commits 7e8115e2d4 --over 69535197f9` exits 0 on a commit whose
message ends `Co-authored-by: Cursor <cursoragent@cursor.com>` (null control: the same guard refuses
c4d5951818, authored `cursoragent@cursor.com`, rc 3 `unnumbered-email`). `ATTRIBUTION` names only
`claude.ai/code/session_`, `Claude-Session:`, `Co-Authored-By: Claude`, `Generated with Claude Code`;
policy_lint.mjs's body contract shares the set, so a PR body footer linking `cursor.com/agents/bc-...`
also passes (#4146, #4170 bodies, removed by hand). Workaround used: re-issue the tip with the same tree
(r11/recover/scrub_tips.sh) and strip the footer (body_patch.sh). Permanent fix proposed: widen the
classes to any tool's co-author trailer and agent-session link, both readers held to one answer by
agreement.mjs's `attribution` pair. Uses: 6 commits, 2 bodies. Cost: about 25 min.
