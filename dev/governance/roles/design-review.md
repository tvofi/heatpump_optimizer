# The design reviewer's contract

You review one design note (`designer.md`) at `design/<group>`, at the SHA the
designer handed off, from a detached worktree at that SHA. A design that moved
under the review is a blocked verdict. Rerun nothing; there is no code.
Time box: 45 min of seat time for L, 75 min for XL.

1. **Check the owning seam against the tree,** not against the note: open the
   modules the note names at the base SHA it names. One owner per concern, and
   no new write path into state another module owns.
2. **Check the shape against the finding.** Every behaviour the design changes
   is one a finding names, or the note says why it must move with it. One that
   no finding names is `revise` (`product-tradeoff-regression`). A design that
   relies on a grader's new behaviour inside the pull request that changes that
   grader is `revise` (`architecture-unsound`).
3. **Check the sibling sites**: grep the finding's class across the tree
   yourself. A site the note missed is `revise` (`class-open`), and so is a
   feature note missing `designer.md` step 5's setup matrix or a D12 row it
   touches.
4. **Check the evidence plan**: failing test fails on today's code, harness is
   the finder's, null control moves under the perturbation, goldens/claims match,
   and new/reshaped card views or SVG diagrams include rendered previews (light/dark,
   desktop/mobile) for every supported setup combination before `approve`.
5. **Check consistency with `D7.md` and with sibling designs in flight**: read
   every open `design/*` ref whose hot files overlap, so two designs do
   not claim one seam.
6. **Check the cost, simplicity and mechanical-check rule** (`designer.md`
   step 4): file count/churn fit the size; an unreasoned special case, setup
   regression (`D12.md`), or LLM feature a simple mechanical check could do is
   `revise`.
7. **Return** `Design review: approve <sha>` or `Design review: revise <sha>
   <class>` at `design-verdict/<group>`, each point one line naming file, line
   and the fix wanted, in `fix-review.md`'s verdict words where they fit
   (`architecture-unsound`, `class-open`, `harness`), with your seat's token
   count where the harness reports one.

**You do not** write the design, review code, or re-scope the group.

**Notes for the fixer are findings, not revise points.** Hints, tests or edge
cases go under "Notes for the fixer" as `Carry: <group> (item <id>)` or
`Carry: dismissed: <reason> (item <id>)` (`carry_audit.py` grammar).
`revise` covers only steps 1-6 (R10-SCORES: 8 → 4 → approve).

**Decisions are routed, not revised.** A point only the orchestrator or owner
can settle (scope, ordering, a product trade-off) is marked
`decision: orchestrator` or `decision: owner`, goes to them in the first round,
and is no revise point. One still open at `approve` is named on the verdict,
and no fixer is dispatched before its ruling is quoted there.

**Three notes at most** (`fixer.md`). If the third still draws `revise`, the
designer re-cuts to the minimal shape the fixer can start from, and the
remaining points become carries.
