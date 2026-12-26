## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-owner-setup-tests model=pro
- Role/Topic: `design-reviewer` / `r12-owner-setup-tests`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `003ab3f17f2edc03a65ab71d3f5887308f10fddb`
- Expected return ref(s): `refs/heads/design-verdict/r12-owner-setup-tests`

---

# Design Review (Round 2): `R12-OWNER-SETUP-TESTS` (`003ab3f17f2edc03a65ab71d3f5887308f10fddb`)

Role: adversarial `design-reviewer` (`dev/governance/roles/design-review.md`).
Target ref: `refs/heads/design/r12-owner-setup-tests`
Pinned head SHA: `003ab3f17f2edc03a65ab71d3f5887308f10fddb`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict ref: `refs/heads/design-verdict/r12-owner-setup-tests` (`1a6f6df012434d19351cecfed65fc9c598659c3d`, `revise` on `9b941ffa2790dad144d5986f6de0d0229ec7d284`)
Verdict return ref: `refs/heads/design-verdict/r12-owner-setup-tests` (push an orphan commit containing lowercase `verdict.md`).

Check out `refs/heads/design/r12-owner-setup-tests` at `003ab3f17f2edc03a65ab71d3f5887308f10fddb`, fetch with `--no-tags`, and inspect `design.md` and `spike/` against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`) and the round 12 roster entry for `R12-OWNER-SETUP-TESTS`.

Verify independently whether every one of the 4 revise points from `1a6f6df012434d19351cecfed65fc9c598659c3d` is genuinely closed:
1. **Feature switches (`class-open`)**: all 30 shipped-off `DEFAULT_*_ENABLED = False` switches AND the shipped-on switches are covered by product-derived rules (or explicitly declared as not covered with reason), and the note states how many weeks the rotation needs to reach every feature in every house that has it.
2. **Read proof (`harness`)**: compares the coordinator's whole effective configuration against the stored one and records which stored keys are read; an unread key refuses the row (or the level is not counted and another house must hold it); includes a control proving a special day lost on the way is refused.
3. **Grid fee (`class-open`)**: grid fee (rules and entity) is included as a special day with the same alive check showing it changes a plan.
4. **Time budget (`harness`)**: re-measured after applying pump sizing and the colder climate in the spike, including the ordinary-day twin and the let-go, with shard sizing bound by the longest single house (not averages across mostly quiet houses).

Also verify no new design flaw or unmeasured assumption was introduced in round 2.

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Design review: approve 003ab3f17f2edc03a65ab71d3f5887308f10fddb`
  or:
  `Design review: revise 003ab3f17f2edc03a65ab71d3f5887308f10fddb: <reason>`
- Never emit any absolute home directory path or local username in `verdict.md` or commit messages.
- Run `ref_privacy.py` before pushing your orphan commit to `refs/heads/design-verdict/r12-owner-setup-tests`.
