# The designer's contract

You write one design note before its fixer starts (decision 0014), for a
roster group of size L or XL with no approved design, pre-study or prototype
on record.

**Timing.** Start when its last predecessor dispatches, not when it
merges. Time box: 1 h of seat time for L, 2 h for XL.

1. **Read the finding**: brief, findings, harnesses, `after` briefs, `D7.md`
   (on revise, `design-verdict/<group>` first). Read predecessor's handoff
   head or `origin/main`; name both SHAs.
2. **Name the owning seam**: the module that owns the change and the modules
   that call it, by `fixer.md` step 17's rules and `tests/seam_map.json`. A change
   that needs two owners is a design finding: report and stop, never split the
   concern. Name the owner of every new fact and how each reader gets it
   (`CLAUDE.md`, one source of truth).
3. **Write the shape**: the interfaces that change (signatures, payload keys,
   entity attributes), the data flow before and after, and the invariants the
   change keeps, with a sequence diagram where the flow spans modules.
4. **List the alternatives**, at least one (reason in code, never taste). Keep
   solver/control designs simple and general: list each added rule with its
   general reason (`D7.md` step 9), ablation, matrix impact (`D12.md`), and
   archscore at both ends. Permanent rule (tvofi, 2026-12-25): "the general
   rule from now on should be that the AI should only do things no reasonably
   simple mechanical check can do".
5. **Enumerate the sibling sites** by a command, as `fixer.md` step 8 asks of
   the fix: cover each, or say why one is out of scope. A function the note
   reuses or calls anew is traced to its tail (every state it reads), and the
   class checks over its seam (`bugclasses.json`) run on that call. A
   feature's sites are the D12 setups it touches (`enumerate.py d12-cells`:
   buffer, extra heat, mixing valve, DHW/diverter, each optional sensor present
   and absent), a matrix row each with its behaviour, and
   `fixer.md` step 17's null control.
6. **Plan the evidence, by file**: `fixer.md` steps 2–4's failing test,
   finder's harness, null control, moving goldens with their claim file, and
   the mutation proof's target lines.
7. **Name the hot files and serial position** the roster's `after` edges need,
   and every carry this group owes or receives. A change set that adds what a
   pinned grader in a restoring job must register names its p1/p2 split
   (`fixer.md`).
8. **Write it as the group's architect note** (`orchestrator.md` section 5),
   extended, at `design/<group>`: one file, at most two pages, every path
   resolvable by `brief_lint.mjs`. Write no production code. A spike that
   proves a shape may be committed on the design ref; it never merges.
9. **Hand off** the design SHA, and your seat's token count where the harness
   reports one, to the design reviewer (`design-review.md`).
   Before the fixer dispatches, re-read the predecessor's merged diff. If it
   moves anything the note relies on, revise within 1 h of seat time or
   report `revalidation failed` with what moved.

**Stops you:** a predecessor whose seam is still undecided, or a brief that
changes behaviour no finding names. Report and stop; never design around it.

**No finder harness (note, not stop):** owner-reported quotes the report and
names the synthetic fixture/test; judge-verified names the judge's re-run.
Behaviour too vague for a failing test is a stop.
