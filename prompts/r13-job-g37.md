## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=R13-ALL-WELL-design model=pro
- Role/Topic: `designer` / `R13-ALL-WELL-design`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d8961387fe21eb771b3eef8d38a3e3a6d626c7f5`
- Expected return ref(s): `refs/heads/design/r13-all-well`

---

# G37: R13-ALL-WELL, one repair of the design

The note: refs/heads/design/r13-all-well at d8961387fe21eb771b3eef8d38a3e3a6d626c7f5. The review: refs/heads/probe/pre-t-review-design-r13-all-well RESULT.md with runs/: one point to cure, four notes.
Push a fast-forward to refs/heads/design/r13-all-well; the text only, and harness changes beside it.
- Point 1(a), decided: whether a measured tank has stayed cold is a fact of the tank's cold alarm group (your G14; its branch names the rule), and the sensor only asks it. No second threshold here. Show in the note which line it gives, and where that line stands among the twelve. Count the healthy year again with away, windows with hot water off and a boost: 0 wrong days is the bar.
- Point 1(b): hot water on and no tank sensor: a sentence of the kind "No fault seen" that says hot water is not measured. 1(c): the year table says which sentence stood on each wrong day.
- Notes 2 to 5 go into the note as steps for the builder.
- RESULT.md on refs/heads/probe/agy-g37, at most 20 lines. An Opus reviewer reads the delta.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g37. "done" only when all of it is pushed and every script ended with rc 0; else "partial".
- One source of truth: every limit, unit, label or state you use is read from the module that owns it; the card reads what the integration publishes. A copy is a fault even when its value is right.
- No kind of house may be worse off: a null control over the golden houses and your own sweep, where nobody uses the new thing.
- Text a person reads: strings.json and all six languages, in plain words.
- No budget is raised; structure metrics you touch go down or stay. Every site you add is pinned or triaged (mutation_table --scope changed --max 0).
- A new module under custom_components/heatpump_optimizer: run dev/audit/rounds/round4/D6/claims.py and tools/audit/product_reads.py --self-test before the push.
- BODY.md, TITLE.txt, RESULT.md on refs/heads/probe/agy-g<number>; no pull request. An Opus reviewer reads the whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g37` within 10 minutes of claiming and every 30 minutes thereafter.
