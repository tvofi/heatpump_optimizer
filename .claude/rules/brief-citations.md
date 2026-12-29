---
description: Wave-brief citations must be linter-resolvable; do not leave them only in plan markdown
paths:
  - ".claude/workflows/*.json"
  - "dev/programme/plan*.md"
  - "dev/programme/HANDOVER.md"
  - "dev/governance/**"
---
# Brief-linter citations

`node tools/policy/brief_lint.mjs` lints each group's `brief` in `.claude/workflows/wave-*-groups.json` and each carry in `dev/programme/carries/carry-<N>.json`. It does not read the plan, the handover, or the role and dimension briefs.

**Where they go.** New programme plans and wave briefs put load-bearing citations in `wave-*-groups.json` (or the linter's input set) in a form that script can resolve. Do not leave critical citations only in free-form markdown. Extending the plan format means extending the linter in the same PR. Do not weaken the linter to fit a citation.

`resume.stage: done` skips a brief. `after:` must name a group in the same file.

**What resolves**

1. **Paths** (`dir/file.ext` or basename, first match) — in the tree, or in the same brief as a tag SHA (7–40 hex, ≥1 `a-f`) or `audit-round2-evidence` carrying them. Tag-only paths without a tag error. Negation ("does not exist") is skipped.
2. **`path:line`** (`foo.py:123` or `foo.py:123-145`) — start line exists (end unchecked), with a quoted phrase, keyword (`return`/`raise`/`assert`/…), or nearby snake_case identifier there or in its `def`/`class`. Missing anchors warn; single-move pins rewrite via `brief_lint.mjs --repin`; multi-place or gone anchors error. Bare `:123` needs `module.symbol`.
3. **Symbols** — `snake_case` (≥2 segments), `SCREAMING_SNAKE`, or `module.symbol`, in tracked tree (not `.claude/`) or at a cited tag. Untracked probe names fail unless tagged.
4. **Metrics and counts** — names a `tests/structure_budgets.json` key; a literal (`max_class_loc 6637 <= 6637`) is always an error; stated tree counts must match. Re-measure at merge base; derive counts, never carry (#581).

**VERSION** — `VERSION x.y.z` or `VERSION a -> b` must match live `VERSION` (checks `a` and `b`). Do not pin a version a stamp will invalidate.

**When a symbol does not exist yet.** `snake_case`, `SCREAMING_SNAKE`, or `module.symbol` tokens—backticked or bare (camelCase ignored)—are symbol citations, so naming a *planned* addition fails lint. Tags cannot rescue it: none hold it.

Three remedies, in order, and **weakening lint is not among them**:

1. **Use hyphenated prose** — *configuration-URL field*, *learn-more link*. Citations check tree claims, not planned additions.
2. **Cite the artifact that does exist** — the issue, the upstream document, the file the symbol will land in.
3. **Where it genuinely exists at a tag, cite the tag**, which is what tag citations are for.

The linter's ref path also resolves at the cited tag, so verify a tag citation actually carries the symbol rather than assuming the tag rescues it.

```
# BAD — only in the plan, or a range whose anchor is gone or sits at several places
tests/entities.py:6042-6062 "return"

# GOOD — in the group's brief, re-anchored, quoted phrase still at the range
tests/entities.py:7305 "does not run ahead"
```
