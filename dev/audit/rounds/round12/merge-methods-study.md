# Round 12 Merge-Methods Study & Round 13 Merge Design (`R12-OWNER-MERGE-METHODS`)

**Status**: Approved design for Round 13 (`R12-OWNER-MERGE-METHODS`). The figures after the study's own cut are in F5; the window closes with the round's stamp.
**Baseline**: `v11.0.0` (`8178ae9f363a`) through `origin/main` `b1664ef07e3f` (`2026-12-28T10:45Z`).

---

## Figures

Every open-window count in this study appears only in this section, paired with its enumerator.

### F1. First-parent landings on `origin/main` (`v11.0.0..origin/main`)

Enumerator:
```bash
git log --first-parent --format='%H|%cI|%s' v11.0.0..origin/main | python3 -c '
import re, sys; from collections import Counter, defaultdict
mp, sq = re.compile(r"Merge pull request #(\d+) from [^/]+/(\S+)"), re.compile(r"\(#(\d+)\)$")
by_day = defaultdict(Counter)
for l in sys.stdin:
    sha, cdt, s = l.rstrip("\n").split("|", 2); d = cdt[:10]
    m1, m2 = mp.search(s), sq.search(s)
    if m1 or m2:
        n = int((m1 or m2).group(1)); br = (m1.group(2) if m1 else "").lower(); sl = s.lower()
        c = ("selftest" if "selftest-absorb" in br or "selftest-absorb" in sl or "absorb main" in sl else
             "record" if br.startswith("record/") or sl.startswith(("record:", "records:")) else
             "dependabot" if br.startswith("dependabot") or sl.startswith("build(deps)") or n in (4779,4780,4782,4956) else
             "batch" if "batch" in br or "batch" in sl or n == 4918 else "single")
    else:
        sl = s.lower()
        c = ("stamp" if sl.startswith("release:") or "stamp" in sl or re.match(r"^v11\.\d+", sl) else
             "nightly" if "ci: record nightly kills" in sl else "other")
    by_day[d][c] += 1
cats = ["single","batch","selftest","record","dependabot","stamp","nightly","other"]
for d in sorted(by_day): print(d, [by_day[d][c] for c in cats], sum(by_day[d].values()))
print("TOTAL", [sum(by_day[d][c] for d in by_day) for c in cats], sum(sum(by_day[d].values()) for d in by_day))'
```

Output (`162` commits = `140` merged PRs [`130` merge commits + `10` squash-merged PRs, `#4779..#4977`] + `15` stamps [`v11.0.1..v11.3.2`] + `7` `ci: record nightly kills`; `0` unclassified):

| Date | Single-PR | Joined-Batch | `selftest-absorb` | `record/*` | Dependabot | Stamp | Nightly Kills | Total | Era |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `2026-12-21` | 7 | 0 | 0 | 1 | 0 | 0 | 0 | 8 | Setup / squash hotfixes |
| `2026-12-22` | 16 | 0 | 3 | 4 | 0 | 4 | 1 | 28 | Serial merge train |
| `2026-12-23` | 42 | 0 | 1 | 2 | 3 | 1 | 1 | 50 | Serial merge train |
| `2026-12-24` | 23 | 0 | 0 | 3 | 1 | 3 | 1 | 31 | Serial merge train |
| `2026-12-25` | 2 | 4 | 0 | 1 | 0 | 4 | 1 | 12 | Joined batches (`#4918–#4923`) |
| `2026-12-26` | 1 | 5 | 3 | 2 | 0 | 2 | 1 | 14 | Joined batches (`#4924–#4944`) |
| `2026-12-27` | 3 | 2 | 1 | 2 | 0 | 1 | 1 | 10 | Joined batches (`#4945, #4954`) |
| `2026-12-28` *(to 10:45Z)* | 2 | 4 | 0 | 1 | 1 | 0 | 1 | 9 | Joined batches (`#4965, #4968, #4971, #4977`) |
| **Total** | **96** | **15** | **8** | **16** | **5** | **15** | **7** | **162** | **140 PRs** |

### F2. Stratified `ci.yml` run telemetry (`2026-12-22..2026-12-24` vs `2026-12-25..2026-12-28`)

Enumerator (queried per calendar day so no day hits GitHub's 1,000-run query cap; active wall time is `updated_at - run_started_at` on `run_attempt == 1`):
```bash
for d in 2026-12-22 2026-12-23 2026-12-24 2026-12-25 2026-12-26 2026-12-27 2026-12-28; do
  gh api --paginate "/repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?created=${d}..${d}&per_page=100" \
    --jq '.workflow_runs[] | {id,event,status,conclusion,run_started_at,updated_at,run_attempt,display_title}'
done
```

Output (`1,147` train-era runs vs `459` batch-era runs; `1,606` total):

| Era | Event Kind | Runs | Success | Failure | Cancelled (%) | Attempt-1 Med Success (n) | Attempt-1 Med Failure (n) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Train (`Dec 22–24`)** | `CI code` (`pull_request`) | 395 | 38 | 76 | 281 (`71.1%`) | `169.5m` (`17`) | `100.1m` (`54`) |
| **Train (`Dec 22–24`)** | `CI edit` (`pull_request`) | 450 | 70 | 202 | 178 (`39.6%`) | `76.1m` (`2`) | `47.9m` (`136`) |
| **Train (`Dec 22–24`)** | `CI review` (`pull_request_review`) | 171 | 86 | 81 | 4 (`2.3%`) | `13.7m` (`39`) | `36.4m` (`67`) |
| **Train (`Dec 22–24`)** | `push` (`main`) | 104 | 6 | 3 | 95 (`91.3%`) | `82.6m` (`6`) | `102.1m` (`3`) |
| **Train (`Dec 22–24`)** | `workflow_dispatch` | 27 | 4 | 7 | 16 (`59.3%`) | `131.8m` (`3`) | `128.6m` (`6`) |
| **Batch (`Dec 25–28`)** | `CI code` (`pull_request`) | 156 | 6 | 35 | 114 (`73.1%`) | `89.7m` (`2`) | `106.3m` (`22`) |
| **Batch (`Dec 25–28`)** | `CI edit` (`pull_request`) | 149 | 23 | 80 | 46 (`30.9%`) | `n/a` (`0`) | `7.2m` (`55`) |
| **Batch (`Dec 25–28`)** | `CI review` (`pull_request_review`) | 95 | 27 | 62 | 6 (`6.3%`) | `5.2m` (`4`) | `6.5m` (`42`) |
| **Batch (`Dec 25–28`)** | `push` (`main`) | 45 | 3 | 8 | 34 (`75.6%`) | `138.5m` (`3`) | `91.9m` (`6`) |
| **Batch (`Dec 25–28`)** | `workflow_dispatch` | 14 | 1 | 5 | 8 (`57.1%`) | `n/a` (`0`) | `100.5m` (`1`) |

Observed single-job `tests / coverage` wall times from live run artifacts: normal Azure runner `49m` (`#4971`) to `57m` (`#4952`), contended runner `90m` timeout (`#4977`, `host_probe.py = 38s`, `2.02×` slower across all 31 fast coverage scripts).

### F3. Lead Time (verdict -> `main` vs PR-opened -> `main`, scoped strictly to F1's PRs)

Enumerator:
```bash
git log --first-parent --format='%H|%ct|%s' v11.0.0..origin/main | python3 -c '
import json, re, statistics, subprocess, sys; from datetime import datetime
mp, sq = re.compile(r"Merge pull request #(\d+) from [^/]+/(\S+)"), re.compile(r"\(#(\d+)\)$")
refs = {r: int(t) for r, t in (l.split() for l in subprocess.check_output(["git", "for-each-ref", "--format=%(refname:short) %(committerdate:unix)", "refs/remotes/origin/verdict/", "refs/remotes/origin/probe/"], text=True).splitlines())}
prs = {p["number"]: p for p in json.loads(subprocess.check_output(["gh", "pr", "list", "-R", "tvofi/heatpump_optimizer", "--state", "merged", "--limit", "250", "--json", "number,createdAt,mergedAt"], text=True))}
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
sw, bw, sv = [], [], []
for l in sys.stdin:
    _, _, s = l.rstrip("\n").split("|", 2); m1, m2 = mp.search(s), sq.search(s)
    if not (m1 or m2): continue
    n = int((m1 or m2).group(1)); br = (m1.group(2) if m1 else "").lower(); sl = s.lower()
    if any(x in br or x in sl for x in ("selftest-absorb", "absorb main")) or br.startswith(("record/", "dependabot")) or sl.startswith(("record:", "records:", "build(deps)")) or n in (4779, 4780, 4782, 4956): continue
    p = prs.get(n)
    if not p: continue
    w = (ts(p["mergedAt"]) - ts(p["createdAt"])) / 3600
    if "batch" in br or "batch" in sl or n == 4918: bw.append(w)
    else:
        sw.append(w)
        if f"origin/verdict/{n}" in refs: sv.append((ts(p["mergedAt"]) - refs[f"origin/verdict/{n}"]) / 3600)
p90 = lambda a: sorted(a)[int(0.9 * (len(a) - 1))]
print(f"single_wall n={len(sw)} med={statistics.median(sw):.2f}h p90={p90(sw):.2f}h | batch_wall n={len(bw)} med={statistics.median(bw):.2f}h p90={p90(bw):.2f}h | single_verdict n={len(sv)} med={statistics.median(sv):.2f}h")'
```

| Cohort | PR-Opened -> `mergedAt` (CI/merge wall) | Verdict -> `mergedAt` (true end-to-end lead) |
|---|---|---|
| **Single-PR (`n=96` work PRs)** | median `7.11 h`, p90 `23.32 h` | median `0.90 h` (`n=79` with `origin/verdict/<PR>`) |
| **Joined-Batch (`n=15` PRs)** | median `5.43 h`, p90 `13.67 h` | median `16.30 h` (`n=16` roster-linked groups with `origin/probe/pre-*`) |

### F4. Batch bookkeeping & governance leakage observed in Round 12

Enumerator:
```bash
python3 -c '
import json, subprocess
r = json.loads(subprocess.check_output(["git", "show", "origin/main:dev/programme/rosters/wave-r12-groups.json"], text=True))
closed = {"done", "absorbed", "deferred", "refused", "refuted", "carries-open", "rca-done"}
open_g = [g for g in r["groups"] if (g.get("resume") or {}).get("stage") not in closed]
anc = set(subprocess.check_output(["git", "rev-list", "origin/main"], text=True).splitlines())
stale = [g["group"] for g in open_g if (g.get("resume") or {}).get("commit") in anc]
open_iss = {i["number"] for i in json.loads(subprocess.check_output(["gh", "issue", "list", "-R", "tvofi/heatpump_optimizer", "--state", "open", "--limit", "250", "--json", "number"], text=True))}
leaked = sorted({n for g in r["groups"] if (g.get("resume") or {}).get("commit") in anc for n in (g.get("fixes") or g.get("issues") or []) if n in open_iss})
print(f"open_groups={len(open_g)} stale_merged={len(stale)} leaked_open_issues={len(leaked)}")'
```

- Stale open roster groups already merged/complete on `origin/main`: `21` (out of `73` roster-open groups).
- Already-fixed open GitHub issues whose constituent `Fixes #<N>` lines were omitted from batch PR bodies (`#4937..#4974`): `59`.

### F5. After the study's cut (`2026-12-28T10:45Z` to `dfbf802919`, `2026-12-30T17:53Z`)

F1 to F4 stand as the study read them. This part was read on 30 December with F1's classes and F3's rules, over REST (`pulls?state=closed`, `actions/workflows/ci.yml/runs?created=<day>`). F1's command, run again over the whole window, prints `211` commits = `186` pull requests + `18` stamps + `7` nightly records; the `49` after the cut are:

| Single-PR | Joined-Batch | `selftest-absorb` | `record/*` | Dependabot | Stamp | Nightly Kills | Total |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 26 | 13 | 4 | 3 | 0 | 3 | 0 | 49 |

- F1's class reads the branch name: `#5003`, a hotfix, counts as a batch because its branch is `hotfix-batchk-m8`.
- `14` of the `39` work pull requests repair a red `main` or its tests by their branch name (`hotfix-*`: `#4987 #4988 #4991 #4993 #4994 #4995 #4999 #5003`; `main-*`: `#5009 #5013 #5022 #5024 #5025 #5030`).

| Cohort after the cut | Opened -> merged | The study's window, read the same way |
|---|---|---|
| Single-PR | median `0.20 h`, p90 `49.46 h` (`26`) | median `7.11 h`, p90 `22.92 h` (`96`) |
| Joined-Batch | median `4.47 h`, p90 `28.26 h` (`13`) | median `5.43 h`, p90 `10.86 h` (`15`) |

Half of the single pull requests merged within 12 minutes of being opened; the hotfixes were not timed apart from the rest. The two p90 of the study's window differ from F3's (`23.32 h`, `13.67 h`) at the same counts and medians; the cause was not looked for.

| `ci.yml` runs created after the cut | Runs | Success | Failure | Cancelled |
|---|---:|---:|---:|---:|
| `CI code` (`pull_request`) | 89 | 3 | 10 | 76 (`85.4%`) |
| `CI edit` (`pull_request`) | 50 | 7 | 23 | 20 (`40.0%`) |
| `pull_request_review` | 64 | 8 | 38 | 18 (`28.1%`) |
| `push` (`main`) | 49 | 0 | 6 | 43 (`87.8%`) |
| `workflow_dispatch` | 1 | 0 | 1 | 0 |

No push run of `main` succeeded after the cut: 43 were cancelled and the six that finished were red.

Roster bookkeeping, F4's command at roster `073e388475`: `13` open groups, `1` of them with its commit on `main` (`R12-OWNER-STATELESS-DOCS`); `57` open issues are named by a group whose commit is on `main`. That is no count of forgotten closing lines: many of these groups moved to round 13 with their issues open on purpose.

Not read: tokens per landed group (no transcripts here) and runner minutes.

---

## Comparison of Round 12 Merge Methods

| Dimension | 1. Serial Merge Train (`merge_train.py` / `train.sh`) | 2. One-by-One Admin Merge (`agy_cloud_admin_merge.py` / `merge_pr.sh`) | 3. Joined Batch PR (`batch_build.py`) |
|---|---|---|---|
| **Throughput** | Peak rate on disjoint work (F1, Dec 22–24); stalls on overlapping conflict magnets because `merge_train.py` stops at the first `recarry` conflict or red check. | Moderate on isolated PRs; every merge dirties open peers touching `strings.json`, `docs/configuration.md`, `coordinator.py`, or `optimizer.py`. | Highest on overlapping production work (F1, Dec 25–28), landing multiple conflict-magnet groups per `main` push and cutting total `ci.yml` run volume by more than half (F2). |
| **Verdict -> `main` Lead Time** | Shortest once verdicted (F3), because a clean head enters the train immediately without waiting for siblings. | Short when clean, but peer `DIRTY` rebases add repeated re-review and CI cycles. | **Longest** end-to-end (F3): constituent groups wait in the assembly queue and pay an additional detached-worktree join review (`batch_build.py check --join`) whenever `batch_build.py build` resolves conflicts, even though PR-open -> merge wall time is shorter once assembled. |
| **Runner Time & Cancellations** | Highest `push`-on-`main` cancellation rate (F2) because frequent single merges trigger `Main cancel` before the forced-full main run finishes; every core-Python PR pays the fixed 31-script `coverage` run individually. | Same per-PR fixed `coverage` cost and `Main cancel` churn as serial train. | Lowest runner cost per landed group (amortizes 1 `coverage` run and 1 `main` push across `2–4` groups, reducing `push` cancellation rate in F2). Note: `CI code` PR cancellation rate is nearly identical across Train and Batch eras (F2), proving PR cancellations are caused by `CI-pr-<N>` `cancel-in-progress: true` on `synchronize` pushes and repeated body edits (`CI edit`), not by merge method. |
| **Tokens / Landed Group** | High rework tokens on conflict magnets (`recarry` conflict -> fix -> re-review -> re-CI). | High coordination tokens. | Lowest when pre-stacked and pre-pinned; **adds** join-review tokens when conflict resolution is non-mechanical, and spikes if a batch exceeds size caps or mixes `LIGHT` and production files. |
| **Governance Integrity** | Preserves fail-closed ruleset `23698884` (`gate` required). | Violates fail-closed ruleset `23698884` enforcement (`#4645`: ruleset-toggle admin merge landed red-gate and unreviewed PRs on `main`). | Preserves ruleset `23698884` when `batch_build.py check` verifies every member's verdicted SHA and join review covers merge resolutions. Round 12 failure modes: omitted `Fixes #<N>` lines and un-synced batch member roster states (F4). |

### Root-Cause Failure Modes to Eliminate in Round 13
1. **Unpinned Mutants Saturating Runner Slots**: Unpinned changed sites on production PRs (`#4952`, `#4970`, `#4972`) spawned `mutation-pins (1..12)` jobs, starving `fast`/`coverage`/`gate` across peer PRs.
2. **Fast-Path Contamination**: Mixing a production file (e.g., `Batch O` `#4977` mixing `optimizer.py` with `INERT` docs, or `Tools Batch 5` carrying a 1-line edit in `custom_components/heatpump_optimizer/quality_scale.yaml`) or a `tests/` file into a fast-path batch triggers full `coverage`.
3. **Slow Azure Runner `pr-contract` Cascade**: Contended VMs (`host_probe.py` spike in F2) time out `tests / coverage` -> missing `coverage.json` -> red `coverage-ratchet` -> red required `pr-contract` -> red `gate`.
4. **`synchronize` / `CI edit` Self-Cancellations**: Mid-run rebases, autofix pushes, and `gh pr edit` body updates drove the `CI code` and `CI edit` cancellation volumes in F2 in both eras.
5. **Batch Bookkeeping Leakage**: Manual batch assembly dropped constituent `Fixes #<N>` lines and left `wave-r12-groups.json` stale on merged batch members (F4).

---

## Decision for Round 13

Adopt a **Three-Route Hybrid Policy** and **retire ruleset-toggle admin merge (`agy_cloud_admin_merge.py`)** from standing merge operations at Round 13 cutover (post-`v12.0.0`):

| Route | Admission Predicate (from `tools/ci/prelude.py`) | Size Cap | Merge Mechanism |
|---|---|---|---|
| **Track A (Fast-Path `LIGHT`, coverage stand-down)** | Zero files matching `PRODUCTION_PREFIXES` (`custom_components/`), `PRODUCTION_FILES` (`hacs.json`, `README.md`, `LICENSE`), `NEVER_LIGHT` (`.github/`), **and** zero files matching `LIGHT_LANES["coverage"]` (`tests/`, `tools/coverage/`). *(Docs, governance, non-coverage tools.)* | 1–6 groups (serial `merge_train.py`, or pure Track A batch when >=3 ready) | `train.sh` / `merge_train.py` (`--merge`, standard ruleset `23698884`) |
| **Track B (Bounded Joined Batch)** | Production PRs (`custom_components/` or `PRODUCTION_FILES`) or `tests/`/`tools/coverage/` PRs that trigger `coverage` and are not excluded by Track S. | `2–4` groups, `<= 45` production files, `<= 3,500` gross changed production LOC (`added + deleted`) | `batch_build.py plan -> build -> check` -> 1 `gate`-checked PR -> `merge_pr.sh --merge` |
| **Track S (Mandatory Serial Exception)** | Any head that: (a) raises any `*_budgets.json` (`budget-raise-gate`, 0013), (b) touches a code-owned policy path requiring `@tvofi` approval at HEAD, or (c) modifies `tests/golden/claimed_drift.txt` or `tests/golden/card_claimed_drift.txt` (`claim-files.md`, `#570`). | 1 PR (never auto-batched) | Serial `merge_train.py` (`--pre-flight` parks for owner/mandate review) |

**Why this split**:
- Track A preserves the sub-hour verdict-to-`main` latency (F3) of `merge_train.py` where `coverage` truly stands down (`tools/ci/prelude.py` lines 118–137).
- Track B amortizes the fixed 31-script `coverage` run and reduces `push`-on-`main` cancellations (F2) on overlapping production and `tests/` work, accepting longer verdict-to-`main` latency (F3) in exchange for eliminating `O(N^2)` conflict-magnet rebases.
- Track S prevents sibling repair commits from invalidating `@tvofi`'s carried approval on budget-raise or code-owned PRs (0013), prevents `*_budgets.json` merge-driver sum drift (`batch_build.py` `BUDGET` warning), and prevents `claimnotes` refusals or `DIRTY` stalls on GitHub's uninstalled clone (`#570`).

---

## Track B Failure-Recovery Protocol (Bisect & Eviction)

When a Track B batch PR turns red in CI after passing pre-push checks:
1. **Single Repair Attempt**: If the failure is an obvious join-resolution or formatting defect localized to a merge commit, the batch builder pushes **one** repair commit, re-runs `batch_build.py check` + join review, and re-runs CI.
2. **Deterministic Eviction**: If the failure is a cross-member interaction, golden drift, or unattributed test failure (or if the repair attempt fails), do **not** iterate on the batch. Identify the offending member (via local scoped `run.sh` bisect on the merge-commit chain), rebuild the batch omitting that member via `batch_build.py plan --member <remaining>...`, re-run `batch_build.py check` (plus join review if any remaining conflict resolution changed), and park the evicted member on its own single-PR branch.
3. **Never Bypass `gate`**: Eviction replaces ruleset-toggle admin merge as the escape hatch for a stuck batch.

---

## Round 13 Policy & Instrument Design

### 1. Policy Changes (split by role contract; owner review required before merge)

- **`dev/governance/roles/orchestrator.md`** *(routing & concurrency ownership)*:
  - Add the Track A / Track B / Track S routing table above (the orchestrator chooses batch membership and routes; `standing-merge.md` never chooses what merges).
  - **Concurrency budget**: Cap active GitHub Actions demand to fit the ~20-slot runner pool while accounting for **all** concurrent consumers: reserve slots for `CI-main` pushes, `CI edit`/`CI review` runs, dynamic `fast` shards (`tools/ci/shards.py`), and Track A PRs — limiting **in-flight Track B production PRs to at most `2` concurrent PRs** (or `3` only when `CI-main` is idle and zero Track A PRs are running).
  - **Anti-cancellation discipline**: Freeze PR branches at handoff and pass the final `BODY-*.md` at `open_pr.sh`/`update_pr.sh` time (avoiding mid-run `gh pr edit` and `synchronize` pushes that drove F2's `CI code`/`CI edit` cancellation rates).
  - **Pre-push mutant pinning**: Require `python3 tests/mutation_table.py --scope changed --base <base> --pin-killed` (on burst compute) followed by `python3 tests/mutation_table.py --scope changed --base <base> --max 0` before `app_push.sh` on Track B PRs, keeping `mutation-pins` at `0` spawned jobs. Any remaining survivor is triaged manually per `dev/governance/rules/ci-autofix.md` (never auto-pinned).
- **`dev/governance/roles/standing-dispatch.md`** *(join review)*:
  - Dispatch a detached-worktree join review (`batch_build.py check --join <item>`) whenever `batch_build.py build` produces conflict resolutions or repair commits on a Track B batch, and after any Track B eviction that alters conflict resolutions.
- **`dev/governance/roles/standing-merge.md`** *(merge execution & post-merge audit)*:
  - Retire `agy_cloud_admin_merge.py` ruleset-toggle admin merge from standing operations at Round 13 cutover (post-`v12.0.0`); all merges land through standard ruleset `23698884`.
  - Extend the load-bearing post-merge issue-closure check (`postmerge.py`) so every Track B merge verifies that **every** constituent group's declared issues closed on GitHub and reports any unclosed issue as `OWED`.

### 2. Incremental Instrument Deltas (over current `origin/main` implementations)

Current `origin/main:tools/audit/seat/batch_build.py` already defines `WHOLE` (including `python3 tests/mutation_table.py --base $PINNED --max 0`), `JOIN_CHECKS`, and `budget_rows()`. Round 13 adds five targeted deltas:

1. **`tools/audit/seat/batch_build.py` (`plan`) — Track Partitioning & Track S Exclusion**:
   - Read `PRODUCTION_PREFIXES`, `PRODUCTION_FILES`, `NEVER_LIGHT`, and `LIGHT_LANES["coverage"]` directly from `tools/ci/prelude.py` (single source of truth) to partition candidates into Track A vs Track B, refusing cross-track mixing unless `--allow-mixed` is passed.
   - Automatically exclude Track S heads (any diff raising a `*_budgets.json` cap, touching code-owned policy paths, or editing `tests/golden/*claimed_drift.txt`) from auto-batching, printing a `SERIAL` line with the reason.
   - Enforce `--max-prod-files 45 --max-prod-loc 3500` on Track B plans.
2. **`tools/audit/seat/batch_build.py` (`check`) — Constituent `Fixes #<N>` Union Refusal**:
   - Collect all `issues[]` / `fixes[]` for every batch member from the active roster plus all `Fixes #<N>` lines from each member's `handoff-body/*` ref, and **REFUSE** a joined batch body that omits any constituent closing reference (preventing F4's issue leakage).
3. **`tools/audit/seat/batch_build.py` (`check`) — Pre-Push Unpinned-Mutant Gate**:
   - Verify `python3 tests/mutation_table.py --scope changed --base <base> --max 0` passes on the joined head (promoting the existing `WHOLE` / `JOIN_CHECKS` command into a required pre-push refusal for Track B).
4. **`.github/workflows/tests.yml` + `tools/ci/sweep.py` (`gate-sweep.yml`) — Capped Slow-Runner Retry Guard**:
   - Gate `tests / coverage` on `host_probe.py`'s `perf_counter()` duration: if `host_probe.py` exceeds `35.0s` on a full 31-script PR run **and `github.run_attempt == 1`**, fail the dedicated `SLOW_RUNNER: fail fast for single retry` step at minute ~3 instead of hitting the 90m timeout cascade; `tools/ci/sweep.py` (invoked by `gate-sweep.yml` on `workflow_run: completed`) detects that failed step on `run_attempt == 1` (with no unrelated code job failures) and posts `rerun-failed-jobs` once (`max_attempts = 1`). On `run_attempt >= 2`, both `tests.yml` and `sweep.py` stand down so the run finishes cleanly and cannot livelock during regional Azure slowdowns.
5. **`tools/audit/seat/postmerge.py` & `tools/audit/seat/roster_sync.py` — Batch-Aware Post-Merge Sync**:
   - Extend `roster_sync.py` to parse `batch_build.py`'s `## What it holds` table on merged batch PRs and feed each constituent group through `roster_sync.py`'s **existing `MERGED` transition** (`roster_lib.closing_stage`, `roster_lib.pending_carries`, and `hold_open` -> `carries-open`, `#2733`) — never unconditionally writing `done`.
   - Extend `postmerge.py` to verify post-merge closure of every constituent group's intended issues, emitting `OWED` for any missed closure.
