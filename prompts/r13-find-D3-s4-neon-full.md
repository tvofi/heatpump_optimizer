## HPO Cloud Seat Dispatch: AUDIT FINDER (NEON PAIR PARTNER)
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/COMMON.md` and your assigned dimension brief under `dev/governance/dimensions/`.
- You are the independent Gemini Neon partner in a two-agent finder pair alongside Claude Code's Opus finder.
- Work read-only from the pinned baseline SHA; every finding requires claim, evidence, standalone reproducible harness, metric, perturbation, and coverage per `dev/audit/config/finding.schema.json`.
- Push ONLY your assigned return ref (orphan commit containing your report JSON/MD + harnesses, zero host paths) and stop cleanly.

--- SEAT ---
HPO_SEAT_KEY: role=finder group=r13-find-D3-s4-neon-full model=pro
- Role/Topic: `finder` / `r13-find-D3-s4-neon-full`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `55cde103d3e296432f6941e51244fbb2a1d0bcea`
- Expected return ref(s): `refs/heads/probe/r13-find-D3-s4-neon`

---

# Round 13 Full-Coverage Continuation: r13-find-D3-s4-neon

- **Start from**: refs/heads/probe/r13-find-D3-s4-neon at 55cde103d3e296432f6941e51244fbb2a1d0bcea (fetch and check out this exact commit!).
- **Return ref**: refs/heads/probe/r13-find-D3-s4-neon (push progress saves along the way, and push with commit subject starting with "final: " ONLY when 100% complete!).
- **OWNER ORDER (31 Dec)**: Coverage MUST be 100% complete (examined == universe in every step, or each remaining cell has a concrete obstacle you tried and name). "Time limit", "box load", and "quiet window" are NOT obstacles — run long steps in the background and wait!
- **Continuation rules**:
  1. Keep ALL existing findings and IDs from 55cde103d3e296432f6941e51244fbb2a1d0bcea.
  2. Do NOT re-run cells already measured in 55cde103d3e296432f6941e51244fbb2a1d0bcea.
  3. Complete EVERY remaining cell in not_reached until examined == universe.
  4. Never include local machine home-folder paths in REPORT.json or commit messages.

## D3 Method (Owner Order)
Split the sites across multiple parallel worker processes on your box. tests/mutation_ledger/killed_by/ names, per site, the script that killed it last: run that script FIRST; a kill there closes the site in seconds. Only a site that survives it runs the rest of its closure and env_drift.py --all (warm the drift cache once, in the background, without a shell limit). Survivors after that are the candidates.
