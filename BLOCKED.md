# BLOCKED: box B15, round 13, seat D3-s3 not started

Step 3 (FINDERS) is refused by a PreToolUse hook. Refusing line, verbatim:

> PreToolUse:Agent hook error: [command hook 4]: frugal: blocked reasoning-tier agent 'general-purpose'. Route locate/map -> frugal:scout, extract/summarise/classify -> frugal:extractor, mechanical edits -> frugal:mechanic or frugal:builder. If the task genuinely needs main-loop breadth, set FRUGAL_ALLOW_EXPENSIVE=1 to allow this session.

- Source: `hooks/guard_expensive.sh` of the synced `frugal` plugin (account-level, not this repository). It refuses `general-purpose`, `Explore`, `Plan`, `claude` and `sage`, and an Agent call with no type.
- The seat's model is claude-opus-5-6. Not done, because each would work around the refusal: setting FRUGAL_ALLOW_EXPENSIVE, or running the finder on Opus under a permitted worker's type.
- Not done either: a `fork`, which would hand the finder this seat's context.
- Attempts: one, refused before the subagent started. No finding, report or CHECK.txt exists.

State: init, toolchain check (OK), prepare (READY, rotation_ok, scopes_ok, scopes_rc 0) and the overlay (sha256 matched) are done.

To unblock, one of: set FRUGAL_ALLOW_EXPENSIVE=1 in the cloud environment's variables; disable the frugal plugin for this environment; or have the brief name the permitted agent type to use. Then fire the box again.
