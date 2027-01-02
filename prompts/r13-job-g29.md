## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=R13-one-source-lists model=pro
- Role/Topic: `fixer` / `R13-one-source-lists`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `af587d87d7a325a82ed59e7513e053f143ff5c0d`
- Expected return ref(s): `refs/heads/handoff-wip/r13-one-source-lists`

---

# G29: no second copy of a list the code already holds (owner's order, built now in spite of the instrument freeze)

The owner: "Build it now anyway, but remember. One source of truth". The code is the source; a tool derives from it, and a stored file never repeats it. Base: refs/heads/handoff-wip/r13-write-door-joined af587d87d7a325a82ed59e7513e053f143ff5c0d. Push to refs/heads/handoff-wip/r13-one-source-lists. Background: both lists below missed the new module day_record.py today and turned #5825 red twice.
1. `tools/audit/product_reads.py`: HOLD_MODULES, typed by hand, goes. The self-test near line 1013 already derives the same set from `census.d16`; that one derivation becomes the only one, a function both the patching and the self-test use. The self-test arm that compared the list with the derivation has nothing left to compare: replace it by one that plants a module with a `log_held` site in a throwaway tree and sees it patched, red when the derivation is narrowed. Same patched modules before and after on today's tree, the two that are patched though they hold no site (if any) named with the reason. Time of a driver run before and after: the derivation is made once.
2. `dev/audit/rounds/round4/D6/claims.py`: a result that compares a documented set with a measured one writes both sets into claims.json and claims.md even when they agree (C35 and every other `documented=... measured=...` or `named=... measured=...`). Write only the differences, both ways, and that the sets agree; the sets themselves stay in the document and in the code. Then a new module, entity or service that is documented rightly changes no stored file. All RESULT lines and verdicts as before.
   Proof: (a) a module, an entity and a service added with its line in the docs: claims.json and claims.md byte-identical; (b) the same without the line in the docs: the claim turns false and names it, one each; (c) today's tree: every verdict as before.
3. No new check, no new step in prepr.sh, no new file, no new list. Whatever else of this kind you meet: one line in the result, not built.
- The diff should remove more lines than it adds outside the self-test. Any text that tells people to regenerate or extend these lists goes too (grep for both names).
- Whole: product_reads --self-test, harness_headers, entities, doc_claims, structure, selftest_wiring; and the instrument page of product_reads if it mentions the list.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g29. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g29` within 10 minutes of claiming and every 30 minutes thereafter.
