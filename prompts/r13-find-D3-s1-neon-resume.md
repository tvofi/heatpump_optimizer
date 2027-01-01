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
HPO_SEAT_KEY: role=finder group=r13-find-D3-s1-neon model=inherit
- Role/Topic: `finder` / `r13-find-D3-s1-neon`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `6a82475ab19a02fbc2d016178f25aeb679d6cdf5`
- Expected return ref(s): `refs/heads/probe/r13-find-D3-s1-neon`

---

# Round 13 Resume: r13-find-D3-s1-neon

## Fixed protocol
- **Start from**: refs/heads/probe/r13-find-D3-s1-neon, fetched fresh at start (enqueued at 6a82475ab19a02fbc2d016178f25aeb679d6cdf5). Resume from your last saved step; do not start over. Keep all existing findings and IDs.
- **Return ref**: refs/heads/probe/r13-find-D3-s1-neon. Progress saves at least every 20 minutes. Commit subject starts with "final: " ONLY when every item of your scope is examined or named with its obstacle (never left out). A push rejected as non-fast-forward means another writer: fetch, merge its rows into yours, push again; never force-push this ref.
- **Long runs**: detached in the background, no timeout, one line per cell flushed to a resumable results file. Do not end your turn while your own run goes; wait on it.
- **HEARTBEAT (mandatory, every 10-20 minutes, and once within 5 minutes of starting)**: push a one-file commit to refs/heads/probe/r13-find-D3-s1-neon-hb (force-push allowed on this ref only) containing HEARTBEAT.json:
  {"seat": "r13-find-D3-s1-neon", "ts": "<UTC ISO>", "model": "<model you run on>", "state": "starting|running|stalled|blocked|final", "step": "<e.g. D0.M4>", "examined": <int>, "universe": <int>, "last_cell": "<id>", "eta": "<UTC ISO or null>", "notes_seen": <highest inbox note number read>, "replies": {"<n>": "<answer>"}, "question": "<question for the coordinator or null>"}
- **INBOX (two-way)**: at every heartbeat, fetch refs/heads/probe/r13-find-D3-s1-neon-inbox (may not exist yet). Act on every note above notes_seen and answer each in "replies".
- Name the model you run on in REPORT.json. Never include local machine home-folder paths in REPORT.json, HEARTBEAT.json or commit messages.

## This seat
Open at 01:40Z: D3.M2 (3270 sites) then M3 to M5 over the result. Use the fast copy-on-write runner. Resume from your last saved step; do not start over.
