Design review: approve cbadbd983ac15a85e5d8ffc3296e292664a687f5

Round 2. Design read at cbadbd983a (design.md) from a detached worktree, judged against e648b60aae. `git diff --stat 60bf20fb40 e648b60aae -- tools/` is empty, so the note's pins at 60bf20fb40 (and at 180261f94a, per its own line 4) hold at e648b60aae. Group size L. Reviewed: `git diff c30d194e72..cbadbd983a`, read against verdict 87da98fead.

Revise points of 87da98fead, both closed:
1. product-tradeoff-regression: closed by section 3f. stuck_arm (cloud_relay.sh:799-810) keeps `HPO_PUSH_STUCK_SECS` (900 s) for every `upd-*.lock` that no relay job holds. A live relay job's lock gets its own knob, default 7200 s. That default sits above the longest figures the carries give (5729 s, carry 6; 60-110 min prepr, carry 6). It is enumerated from the fix's own `REAPED ... after <s> s` log lines. Row (vii) covers the 20-min silent case and the past-bound case, with a hand-run lock at 20 min as the null control, and a 900 s mutant that fails the 20-min row. `git grep HPO_PUSH_STUCK_SECS -- tools` has only cloud_relay.sh:776/799/802/803 and instruments/cloud_relay.sh.md:69, and the note names both files.
2. architecture-unsound: closed by section 7. It names design/r11-carry-toolchain at 19ccdd8060, the current ref, approved by design-verdict cc359be89f. The RCA file goes to whichever group merges first, and the second group cites it. The slot trees level to tools_level's one ref (origin/main, then origin/toolchain/stable). This agrees with the toolchain note's line 62 ("C rebases on R11-CARRY-RELAY-P12 ... if either lands first") and its line 104.
The four carried notes (dr-term-rows, dr-nobody-gate, dr-carry4-detached, dr-6b-queue) are answered in sections 6, 3d/6(iv), 2 and 2/7.

Decision routed (decision: orchestrator), still open at approve: the roster puts this group at `resume.stage: deferred` in dev/programme/rosters/wave-r11-groups.json (the group at line 3964). Its note reads "deferred to the round-11 end-of-round triage with the proposals (owner ruling 2026-11-17); survivors are built in R12". The design's last note repeats this. No fixer is dispatched until the orchestrator quotes the ruling that moves the stage.

Notes for the fixer (not revise points):
- The section 3f enumerator reads only jobs that ended with a REAPED line. A job killed by hand past the bound reaps as `update ended without status`, rc 1, and counts too, so the max that resets the default is not censored. The body states n beside p90 and max. Carry: R11-CARRY-RELAY-P12 (item dr-bound-censor)
- STUCK_PY matches a live relay job by its branch-lock name (`upd-<branch, / as ->.lock`, cloud_relay.sh:777-779). It reads the job directories' recorded lock names, never a name rebuilt from the branch. Row (vii) includes a hand run whose branch has no live relay job but shares a name prefix with one, and that run stays at 900 s. Carry: R11-CARRY-RELAY-P12 (item dr-stuck-name)

Decisions routed: one, above (orchestrator).

Tokens: not reported by the harness.
