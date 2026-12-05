Design review: approve 7a9d662e73c0afce8f1f48a2d110b13504132ad0

Judged against base 2d6151ee6755c3b477828f2bac966286e4f02a7f, from a detached worktree at the design SHA (one file, design.md).

Steps 1-6, as checked against the tree at the base:
1. Seam: reader docs only (README.md, docs/*.md, docs/img generators, tests/doc_claims.py). Production is read, never written. No second owner.
2. Shape vs findings: every doc move maps to a named finding. D5-s2-01 (structure.py at base: dup_paragraph 15 = 6 README~configuration.md + 9 inside configuration.md; dup_fence 4 = 3 setup-flow pairs + README.md:892~docs/how-it-works.md:54); D5-s2-02 orphan_doc 2; D5-s2-08 how-it-works.md:1045 "60 minutes for indoor and tank" against const.QUIET_STORE_MAX_AGE_MINUTES 360.0 (const.py:325-330, 1816, 1821, 1831-1833); D5-s2-10 against thermal_model.dhw_enabled_from_config (thermal_model.py:1182, switch first, then volume/sensor/windows). The setup-flow and interval de-duplication is D5-s2-01's own dup_fence. tests/doc_claims.py is not a pinned grader (tools/ci/sweep.py pinned_graders: briefs, policy-docs, env-matrix, wave-script, codeql), so rewriting the R9-WEB-4 predicate (doc_claims.py:2880-2889) in the same PR is graded at head.
3. Siblings: the remaining I5 sweep instances (dangling_refs.py) are tools/ and tests/ comments owned by R11-SEAM-comments-production, -tests and -governance-text; the N-comment-style sweep is production and test comments held by the two comment groups (ADR-010). No reader-doc site is missed: barrier arm (2) requires dup_paragraph and dup_fence zero, which closes every row the harness lists.
4. Evidence: both new arms are red at base (dup_paragraph 15, dup_fence 4, orphan_doc 2; the 60-minute sentence). Harnesses are the finder's (dev/audit/rounds/round11/D5/s2/, D6/s1/, D6/s7/). Goldens none, claim files byte-identical: right for text-only.
5. Sibling designs: R11-SEAM-combi-split edits README.md rows and check_combi_dhw_split in tests/doc_claims.py; this group runs after it. No open design claims the I5 barrier or the reader-doc seam.
6. Cost: about a dozen files, all docs plus one test script. Fits L.

Carry 1 null checked: configuration.md:156 and the modbus_prefill.py:253 condition (water control and two_zone_enabled) agree; config_flow.py:2431-2438 refuses a flow target without two zones.

Notes for the fixer (each is a carried observation, not a revise point):
- design.md section 3A says "seven wizard/options pairs". structure.py at the base lists nine within docs/configuration.md: 174/388, 280/1260, 281/478, 283/1261, 284/1262, 285/421, 287/477, 288/480, 290/482. Re-derive the count at your base and cover every row; arm (2)'s zero enforces it. Carry: R11-SEAM-docs (item dr-a1)
- Removing the interval figure also means removing 'mermaid-one-interval' from NAMES at docs/img/readme/render_mermaid.mjs:28, then re-running the generator so mermaid_figures.json is rewritten, not edited by hand. Re-point the null control at tests/doc_claims.py:4422 as the note says. Carry: R11-SEAM-docs (item dr-a2)
- Section 3B: the buffer tank (const.py:1816) and wood-tank probes have different limits: buffer 360, wood tank top and bottom 60. Name them so "tank" cannot be read as covering both. Re-read the whole INPUT_MAX_AGE_MINUTES map, including the later additions at const.py:1816-1909, at your base. Carry: R11-SEAM-docs (item dr-a3)
- Barrier arm (1), "defaults.py's 57 pairs": that is a stated count. Derive it from the ported list at your base; do not carry 57. Carry: R11-SEAM-docs (item dr-a4)
- Carry 0 asks for a re-take "on the host that recorded them". P40 (tests/card_browser.mjs:1108-1115, tests/doc_claims.py:4232) compares size and structure, not pixels, so any host passes the gate. The PR body names both the recording host and the original host, and says whether they are the same. Carry: R11-SEAM-docs (item dr-a5)
- setup.md (since 6000dbf8d6) and configuration.md carry the setup-flow diagram inline. After the cut, each needs a link that lands on README's Quick start anchor on the built site. tools/site/build_docs.mjs refuses an anchor to a missing heading, so run it. Carry: R11-SEAM-docs (item dr-a6)

Decisions open: none.
Seat token count: not reported by this harness.
