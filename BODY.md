Owner ruling of 25 December: the Cursor rules stay, and Cursor's and Antigravity's general rules are generated from the canonical ones, with only platform details added by the platform.

Decision: nothing beyond today's two generators is needed. All general rule text was already generated. The hand-written Antigravity text sat inside the two generators as string literals; it moves, unchanged, to `tools/policy/platform_antigravity.md`.

| file a platform loads | general text generated | general text written by hand | platform's own details |
|---|---|---|---|
| `AGENTS.md` (Antigravity, Codex, ZCode) | none | none: a pointer to `CLAUDE.md` that states no policy | none |
| `.cursor/rules/*.mdc` | all of each rule (`rules_sync.mjs`) | none | frontmatter only, rendered by code; Cursor needs no details file |
| `.agents/skills/steward/SKILL.md` | verbatim copy of the steward skill | none | none |
| `.agents/skills/policy-rules/SKILL.md` | rule index | none | two intro sentences, now section `index` |
| `.agents/hooks.json` | from `.claude/settings.json` | none | tool-name mapping in `rules_sync.mjs` code |
| plugin `rules/AGENTS.md` | `CLAUDE.md` verbatim | none | adapter header, now sections `header` and `header-minimal` |
| plugin `skills/hpo-orchestrator/SKILL.md` | link to the orchestrator contract | see below | runbook, now section `orchestrator` |
| plugin `orchestrator.md`, `hpo-steward`, `hpo-policy-rules` and references | copies of the canonical files | none | skill frontmatter rendered by code |
| `tools/audit/seat/instruments/agy_*.md`, the `agy_*` scripts | not loaded as rules by either platform | n/a | instrument docs and tools |

Left for the owner to judge, moved verbatim as Antigravity details rather than into policy: the runbook and header carry sentences phrased as rules that `CLAUDE.md` and `orchestrator.md` do not state (never use `merge_train add`; one PR per queue file; at most 5 local subagents; no heavy local runs; fix reviewers inherit the top model; never touch DX0 hosts; never edit the main checkout; no session lock or GitHub action without owner go-ahead; takeover only on go-ahead). Making any of them bind every seat is a rule change this job does not make.

One shared reading of the canonical rules for the two routes was not done: one route is Node on the working tree, the other Python on a git ref, and sharing would add code. No third route. Nothing under `.cursor/` or `.agents/` changed or was removed.

Also fixed: `--if-changed` now counts the platform file as a source, so a changed detail is not served from cache.

## Head

8d8c15c19f45e12b1ed79b27c66f688f36b7712f

## Mutation proof

On the real tree at this head, each went red with rc 1 and was reverted: a line appended to `.cursor/rules/claim-files.mdc` (DRIFT, differs); that file removed (DRIFT, missing); a platform-file edit committed after the plugin was generated (`--check`: DRIFT rules/AGENTS.md). The self-tests of both generators gained checks for a missing rule, a changed platform file and a hand-edited plugin file.

## Null control

At the merge base both self-tests passed and `rules_sync.mjs --check` was clean. The plugin rendered before and after the change differs only in the plugin directory's own path.

## Figures

none

## Red checks

none. The body lint's red-history read and the code-keyed `prepr.sh` steps were not run in this box (scoped run).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
