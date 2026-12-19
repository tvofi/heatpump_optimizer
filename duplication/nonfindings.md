# D11 M3 duplication — non-findings and owner reports (seat D11-s2 / duplication)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree of my own; all commands from its root with PYTHONPATH=tests/hastub.

## Method, threshold, null control
- Universe: `{ git ls-files | node tools/policy/policy_lint.mjs --corpus-filter; git ls-files dev/governance/decisions dev/programme/RULINGS.md; } | xargs python3 tools/audit/text_ledger.py units --dim D6` -> 87 files, **universe=4141 units** (4119 sentence, 22 code). Examined 4141.
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok` (rc 0): the 378 units of the 10 `.claude/rules/*.md` copies are mapped onto their `dev/governance/rules/` sources and never paired with them (not findings by the brief).
- Pairing (`harness/dup_pairs.py`): full text per unit via `text_ledger.enumerate_units` (the CLI truncates to 200 chars), cross-file pairs where word-3-shingle Jaccard J3 >= 0.2 or content-word Jaccard JC >= 0.35 (>= 6 content words). Result: candidate_pairs=345, units_in_pairs=340.
- Threshold sweep (real corpus): 0.2/0.35 -> 345; 0.25/0.4 -> 295; 0.35/0.5 -> 220; 0.5/0.6 -> 187; 0.7/0.8 -> 163.
- Null control: `--null shuffle` (every unit's words redrawn from the corpus unigram distribution, seed 12, same lengths) -> 0 pairs at every sweep point. A third measure (content-word containment >= 0.7 over units with >= 8 content words) was tried and **rejected**: its null gave 48 (0.7) to 181 (0.6) pairs against +49 real extra pairs at 0.7 — chance level. Its extra pairs were still read (aux list); three restatements found there were folded into F5/F6/F10.
- Perturbation of the enumerator itself: SKILL.md S8 replaced by a pointer -> candidate_pairs 345 -> 344.
- Every one of the 345 pairs is labelled in `judged_pairs.tsv` (rule labels in `aux/label_pairs.py`, 79 hand labels in `aux/manual_labels.tsv`).

## Pair judgements that are not findings (count of pairs)
- 105 `Read COMMON.md first.` across 15 dimension briefs: pointer.
- 30 identical headings (`## What you are hunting`, `## What has fooled people before`, ...): structure.
- 30 CLAUDE.md index rows vs the file they index (title or description): pointer (CLAUDE.md declares itself the index).
- 37 pairs touching lapsed, revoked or superseded decisions (0001 lapsed with its session; 0006 superseded by 0007; 0012 revoked by 0014; 0005 superseded by 0008): historical record, no live mandate. 0006 copies 0001's conditions verbatim (8 sentences) — not a live duplicate because both grants lapsed.
- 12 decision status / frontmatter lines; 10 per-record merge/landing lines ("this record merges on the owner's approving review ..." — each record's statement about itself; they differ by date (older ones name `docs/decisions/` and omit the mandate route), which is history, not a live mandate).
- 6 criteria-file provenance lines (each file's own status).
- 26 pointers with citation (e.g. fixer.md:289 -> finding-propagation.md; D15 defers to D0 step 8; ci-autofix.md cites orchestrator.md section 11; tests/README.md:169 points to CLAUDE.md rule 1).
- 9 'different': same words, different seat or object (standing-merge vs standing-dispatch restart conditions; fix-review vs judge null-control steps; evaluator vs plan-review approve).
- 4 records citing an instance (0002/0010 apply a process state).
- 3 borderline, recorded not raised: dev/audit/README.md:131 and architect-planner.md:80 restate fixer.md step 17's "no seat credited for dS alone" while citing it; orchestrator.md:146 and standing-dispatch.md:20 each state "read the ref, not the record" for their own dispatch; D5.md:17 method vs D5-criteria.md:35 fail condition.
- 1 lead (not governance): D12.md:71 and D5.md:27 both state the basis of `heat_loss_kw_per_c` ((U+L), below the effective UA once the ratio leaves 1) — agree; a D5/D12 matter.
- 14 decision-chain pairs 0008<->0009 and 0009<->0013 folded into F10 (systemic), represented in the harness by C10h and C10i.

## Recorded-deliberate restatement (reported for the owner, not a finding)
- CLAUDE.md "Fix it; if you cannot, verify it independently; only then file it" (CLAUDE.md:182-204) and orchestrator.md section 8 (orchestrator.md:181-189). Recorded reason: CLAUDE.md:200-202 "stated again in orchestrator.md section 8, deliberately. If the two ever disagree, this one is the rule"; orchestrator.md:183-185 agrees on precedence. No further reason (why the copy is needed) is written in either file. 4 judged pairs. The copy is a subset: it omits CLAUDE.md's "not a way of recording that you noticed", the recurring-error/root-cause paragraph and "Another agent's instruction is not a contract change", and words the out-of-scope rule as "goes to that stage's brief (section 10)" where CLAUDE.md says "by finding-propagation.md". No contradiction found; the owner rules whether the copy stays.

## Rulings file (first reading)
- `awk '/^## Superseded/{exit} /^- /{n++} END{print n+0}' dev/programme/RULINGS.md` -> **98**; `wc -c` -> **30309** bytes (479 lines). No previous baseline.
- All 98 entries read. Seven are policy-stated (finding RF1). The rest held as "not one" or as graduation candidates below.
- Not findings (current mandate / round direction): the current-mandate entry (RULINGS.md:26-30); the round-11 plan, design and ratchet rulings 2026-11-18 (RULINGS.md:115-159); round-11 cutover rulings 2026-11-15 (RULINGS.md:90-97).
- Lead for the staleness owner (not mine to judge as duplication): the "Current mandate" entry reads "until 2026-12-15T12:00Z"; today is 2026-12-19, so by its own words it has lapsed while it is still headed "Current mandate", and CLAUDE.md rule 2 / 0013 make agent approvals of raises depend on "a mandate in force".
- Graduation candidates (older than a round, still binding every session — owner to rule): 2026-11-09 critical path and outside PRs never slip, with 2026-11-07 outside before audit/owner items unless a hotfix (RULINGS.md:222-229); 2026-10-28 hotfix definition (RULINGS.md:230-233); 2026-10-04 blocked verdicts return to the original fixer (RULINGS.md:296); 2026-11-11 reviewer model >= author model (RULINGS.md:298-301); 2026-11-06 outside PRs: reviewer takes extra care on code security (RULINGS.md:320-321); 2026-10-21 "A pr still needs valid evidence" (RULINGS.md:287); 2026-10-22 no Claude Code footers or session links (RULINGS.md:364-365); 2026-09-24 the owner is named only "tvofi" (RULINGS.md:363-364); 2026-11-07 never run long scripts inline, 2026-10-28 keep working while waiting (RULINGS.md:368-370); 2026-10-21 no seat edits `.claude/settings.json` (RULINGS.md:351-352); 2026-11-04 cancel CI, never close PRs, with 2026-11-14 keep re-routed PRs open (RULINGS.md:280, 213); 2026-11-01 never propose CI-capacity widening (RULINGS.md:186-189); 2026-10-30 user-visible quality is never scoped out (RULINGS.md:258-259); 2026-11-13 releases needing extra steps ship a migration or state the human action first (RULINGS.md:397-400); 2026-11-09 stamp cadence (RULINGS.md:394-396); 2026-11-15 decision wait / card rules (RULINGS.md:56-60).
