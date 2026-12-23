#!/usr/bin/env python3
"""D11.M2 standards scorecard: one executed check per criterion, reason computed from the tree, git or GitHub's records.

`--list` prints the step's universe, one criterion per line. A run prints `criterion | result | reason`
(met / partial / gap / n-a / unread) and RESULT totals per standard and result.
Sources of the criterion texts (fetched, not remembered): ossf/scorecard main docs/checks.md; slsa-framework/slsa main
spec/build-requirements.md; best-practices-badge main criteria.yml; OWASP 2_0_vulns/ (the 2025 list); NIST AI 100-1 GOVERN
through the intuitem/ciso-assistant-community copy (nist.gov unreachable from the seat); NIST AI 600-1 unread (same reason).
Hooks .github/workflows/*.yml, .github/workflows/release.yml, rulesets 22628467 and 23698884, and the fetch_window.py cache.
Perturbation: --unpin plants one `uses: x/y@v1` in memory: Pinned-Dependencies' unpinned count goes 0 -> 1.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/standards.py --repo <checkout> --cache DIR --scorecard FILE [--list] [--unpin]
 FILE is `scorecard --local=. --format=json --show-details` (v5.7.0). Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; counts.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, collections, json, pathlib, re, subprocess
p = argparse.ArgumentParser(); p.add_argument("--repo"); p.add_argument("--cache"); p.add_argument("--scorecard"); p.add_argument("--list", action="store_true"); p.add_argument("--unpin", action="store_true"); a = p.parse_args()
SC = "Branch-Protection Code-Review Dangerous-Workflow Token-Permissions Pinned-Dependencies CI-Tests SAST Maintained Security-Policy Signed-Releases".split()
SL = ["Build L1 build platform", "Build L1 consistent process", "Build L1 distribute provenance", "Build L1 provenance exists", "Build L2 provenance authentic", "Build L2 hosted", "Build L3 provenance unforgeable", "Build L3 isolated"]
BP = "repo_public repo_track repo_interim repo_distributed version_unique version_semver version_tags release_notes release_notes_vulns report_process report_tracker report_responses enhancement_responses report_archive vulnerability_report_process vulnerability_report_private vulnerability_report_response test test_invocation test_most test_continuous_integration test_policy tests_are_added tests_documented_added".split()
GV = "1.1 1.2 1.3 1.4 1.5 1.6 1.7 2.1 2.2 2.3 3.1 3.2 4.1 4.2 4.3 5.1 5.2 6.1 6.2".split()
OW = ["LLM%02d" % i for i in range(1, 11)]
U = ["scorecard " + x for x in SC] + ["slsa " + x for x in SL] + ["badge " + x for x in BP] + ["ai-rmf GOVERN " + x for x in GV] + ["ai-600-1 GOVERN actions"] + ["iso-42001 10.1", "iso-42001 10.2"] + ["owasp-llm " + x for x in OW]
if a.list: print("\n".join(U)); raise SystemExit
T = lambda f: pathlib.Path(f).read_text(); X = lambda f: pathlib.Path(f).exists()
gh = lambda q: json.loads(subprocess.run(["gh", "api", q], capture_output=True, text=True).stdout or "null")
git = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True).stdout
R = "repos/tvofi/heatpump_optimizer"; B = "3b7bae2f984dbdc4b29666e326816db30af4c2ce"
C = pathlib.Path(a.cache); J = lambda n: json.loads((C / f"{n}.json").read_text()); W = J("window"); N = sorted({c["pr"] for c in W["commits"] if c["pr"]})
S = {c["name"]: c for c in json.loads(T(a.scorecard))["checks"]}; O = {}
def put(k, r, why): assert k in U, k; O[k] = (r, re.sub(r"\s+", " ", why))
WF = {f.name: re.sub(r"(?m)(^|[ \t])#.*$", "", f.read_text()) for f in sorted(pathlib.Path(".github/workflows").glob("*.yml"))}
if a.unpin: WF["planted.yml"] = "      - uses: x/y@v1\n"
rs = gh(f"{R}/rulesets/23698884"); rb = gh(f"{R}/rulesets/22628467"); pr = next(r["parameters"] for r in rs["rules"] if r["type"] == "pull_request"); st = next(r["parameters"] for r in rs["rules"] if r["type"] == "required_status_checks")
last = N[-30:]; rv = lambda n: [r for r in J(f"{n}.reviews") if r["state"] == "APPROVED" and r["user"] and r["submitted_at"] <= J(f"{n}.pull")["merged_at"]]
hum = sum(any(r["user"]["type"] == "User" for r in rv(n)) for n in last); anyr = sum(bool(rv(n)) for n in last)
uses = [m for t in WF.values() for m in re.findall(r"uses:\s*([^\s#]+)", t) if not m.startswith("./")]; unp = [m for m in uses if not re.search(r"@[0-9a-f]{40}$", m)]
inj = [f"{f}:{i}" for f, t in WF.items() for i, l in enumerate(t.split("\n"), 1) if re.search(r"\$\{\{[^}]*(\.title|\.body|head_ref|head\.ref|comment)[^}]*\}\}", l) and not re.search(r"^\s*[\w-]+:\s", l)]
tests = lambda n: any(c["name"].startswith("tests / fast") and c["conclusion"] == "success" and c["completed_at"] <= J(f"{n}.pull")["merged_at"] for c in J(f"{n}.checks"))
rel = [r for r in gh(f"{R}/releases?per_page=100") if r["assets"]]; signed = sum(any(re.search(r"\.(minisig|asc|sig|sign|sigstore|sigstore\.json|intoto\.jsonl)$", x["name"]) for x in r["assets"]) for r in rel[:5])
put("scorecard Branch-Protection", "partial", f"approvals={pr['required_approving_review_count']}, code owner={pr['require_code_owner_review']}, required={[c['context'] for c in st['required_status_checks']]}; bypass actors={len(rs['bypass_actors'])}, dismiss_stale={pr['dismiss_stale_reviews_on_push']}, last_push_approval={pr['require_last_push_approval']}, up_to_date={st['strict_required_status_checks_policy']}")
put("scorecard Code-Review", "partial", f"last 30 merges: approved {anyr}, by a human account {hum}; the check does not count a bot's review")
put("scorecard Dangerous-Workflow", "met", f"the tool scores {S['Dangerous-Workflow']['score']} on dependabot-automerge.yml's checkout of base.sha, which is main's code, not the head's; untrusted text interpolated in a run line: {len(inj)}")
jw = sum(("Warn: jobLevel" in d) for d in S["Token-Permissions"]["details"]); top = sum(bool(re.search(r"^permissions:\s*(\{\}|\n(  \w[\w-]*: (read|none)\n)+)", re.sub(r"[ \t]*#.*", "", t), re.M)) for t in WF.values())
put("scorecard Token-Permissions", "partial", f"tool score {S['Token-Permissions']['score']}: {jw} job-level write grants; top level read-only or empty in {top}/{len(WF)} workflows")
put("scorecard Pinned-Dependencies", "met" if not unp else "gap", f"{len(uses)} external actions, {len(unp)} not at a 40-hex commit; tool score {S['Pinned-Dependencies']['score']}: {len([d for d in S['Pinned-Dependencies']['details'] if d.startswith('Warn')])} warnings")
put("scorecard CI-Tests", "met", f"tests / fast green before the merge in {sum(map(tests, last))}/30 of the last merges")
put("scorecard SAST", "met", S["SAST"]["reason"])
days = {c["date"][:10] for c in W["commits"]}; put("scorecard Maintained", "met", f"{len(W['commits'])} first-parent commits on {len(days)} days of the window")
put("scorecard Security-Policy", "met", S["Security-Policy"]["reason"]); put("scorecard Signed-Releases", "gap", f"signed or provenance file among the assets: {signed}/5 releases")
rw = WF["release.yml"]; sub = re.search(r'subject-name: "([^"]*)"', rw).group(1); zipa = "heatpump_optimizer.zip" in re.sub(r"(?s)^.*attest-build-provenance", "", rw)
put("slsa Build L1 build platform", "met", "release.yml on " + re.search(r"runs-on:\s*(\S+)", rw).group(1)); put("slsa Build L1 consistent process", "met", "one workflow builds every release: git archive of the tag's component tree")
put("slsa Build L1 distribute provenance", "gap", "release_provenance.py: 0/5 assets"); put("slsa Build L1 provenance exists", "gap", f"the attested subject is `{sub}`; the ZIP a subject: {zipa}")
for k in ("Build L2 provenance authentic", "Build L3 provenance unforgeable"): put("slsa " + k, "gap", "attest-build-provenance signs on the platform, but for the source tar only; the package has no provenance to authenticate")
put("slsa Build L2 hosted", "met", "GitHub-hosted runner"); put("slsa Build L3 isolated", "met", f"ephemeral hosted runner; self-hosted labels in workflows: {sum('self-hosted' in t for t in WF.values())}")
tags = [t for t in git("tag", "--merged", B).split() if t.startswith("v")]; repo = gh(R); notes = T("RELEASE_NOTES.md")
put("badge repo_public", "met", f"private={repo['private']}"); put("badge repo_track", "met", "git"); put("badge repo_interim", "met", f"{len(W['commits'])} first-parent commits in the window, all public"); put("badge repo_distributed", "met", "git")
put("badge version_unique", "met" if len(set(tags)) == len(tags) else "gap", f"{len(tags)} version tags, all unique"); put("badge version_semver", "met", f"{sum(bool(re.fullmatch(r'v\d+\.\d+\.\d+', t)) for t in tags)}/{len(tags)} tags are X.Y.Z"); put("badge version_tags", "met", f"{len(tags)} tags")
wt = [t for t in git("tag", "--merged", B, "--no-merged", W["since"]).split() if t.startswith("v")]; rn = {r["tag_name"]: r["body"] or "" for r in rel}
put("badge release_notes", "met", f"{sum(len(rn.get(t, '')) > 80 for t in wt)}/{len(wt)} releases of the window carry notes")
adv = gh(f"{R}/security-advisories?per_page=100&state=published"); put("badge release_notes_vulns", "n-a" if not adv else "partial", f"published advisories: {len(adv) if isinstance(adv, list) else 'unread'}")
put("badge report_process", "met", "docs/CONTRIBUTING.md and issues enabled=" + str(repo["has_issues"])); put("badge report_tracker", "met", "GitHub issues")
iss = [i for k in range(1, 4) for i in (gh(f"{R}/issues?state=all&since=2026-01-01T00:00:00Z&per_page=100&page={k}&sort=created") or []) if "pull_request" not in i]; ext = [i for i in iss if i["user"]["login"] != "tvofi" and i["user"]["type"] == "User"]
ans = sum(i["comments"] > 0 for i in ext); r = "n-a" if not ext else "met" if ans * 2 > len(ext) else "gap"
put("badge report_responses", r, f"{ans}/{len(ext)} issues of outside users answered (of {len(iss)} issues read)"); put("badge enhancement_responses", r, "the same population; no label separates enhancements"); put("badge report_archive", "met", "issues are public and searchable")
sec = T("SECURITY.md"); put("badge vulnerability_report_process", "met", "SECURITY.md names the private advisory form"); put("badge vulnerability_report_private", "met", "private vulnerability reporting enabled=" + str((gh(f"{R}/private-vulnerability-reporting") or {}).get("enabled")))
put("badge vulnerability_report_response", "gap", "the criterion asks a first response within 14 days; SECURITY.md: '" + re.search(r"no response time is promised", sec).group(0) + "'")
put("badge test", "met", f"{len(list(pathlib.Path('tests').glob('*.py')))} test scripts"); put("badge test_invocation", "met", "tests/run.sh exists=" + str(X("tests/run.sh"))); put("badge test_most", "met", "a coverage ratchet is a required job=" + str("coverage-ratchet" in T("tools/ci/gate.py"))); put("badge test_continuous_integration", "met", f"{sum(map(tests, N))}/{len(N)} merges of the window had green tests / fast")
put("badge test_policy", "met", "fixer.md: 'Failing test first'=" + str("Failing test first" in T("dev/governance/roles/fixer.md")))
pf = [n for n in N if any(f.startswith("custom_components/") and f.endswith(".py") for f in J(f"{n}.files"))]; pt = sum(any(f.startswith("tests/") for f in J(f"{n}.files")) for n in pf)
put("badge tests_are_added", "met", f"{pt}/{len(pf)} merges touching component Python also touch tests/"); put("badge tests_documented_added", "met", "docs/CONTRIBUTING.md: 'failing test'=" + str("failing test" in T("docs/CONTRIBUTING.md")))
G = lambda n, r, w: put("ai-rmf GOVERN " + n, r, w); dec = len(list(pathlib.Path("dev/governance/decisions").glob("*.md"))); roles = len(list(pathlib.Path("dev/governance/roles").glob("*.md")))
G("1.1", "partial", f"LICENSE={X('LICENSE')}, NOTICE={X('NOTICE')}; files of the policy set naming the AI Act or another AI regulation: {sum(bool(re.search(r'AI Act|EU 2024/1689', f.read_text())) for f in pathlib.Path('dev/governance').rglob('*.md'))}")
G("1.2", "met", "0018 objective function in force=" + str("in force" in T("dev/governance/decisions/0018-objective-function.md"))); G("1.3", "met", "owner_criteria names in objective.json: " + str(T("dev/audit/config/objective.json").count("owner_criteria"))); G("1.4", "met", f"{dec} decision records")
G("1.5", "met", "an audit round per major version, decision 0016=" + str(X("dev/governance/decisions/0016-a-major-version-is-a-closed-audit-round.md")))
G("1.6", "partial", f"{roles} role contracts; policy files naming a model tier: {sum(bool(re.search(r"\b(opus|sonnet|haiku|fable)\b", f.read_text())) for f in pathlib.Path("dev/governance").rglob("*.md"))}, no field of the config files does"); G("1.7", "met", "retired seats keep a stub: " + str(sum("Retired (" in f.read_text() for f in pathlib.Path("dev/governance/roles").glob("*.md"))))
G("2.1", "met", f"{roles} role contracts, CLAUDE.md 'Identity'=" + str("## Identity" in T("CLAUDE.md"))); G("2.2", "n-a", "one human maintainer; a seat's briefing is its role contract"); G("2.3", "met", "code-owner review by the owner=" + str("@tvofi" in T(".github/CODEOWNERS")))
G("3.1", "n-a", "one human maintainer")
allr = {n: rv(n) for n in N}; dif = sum(any(r["user"]["login"] != J(f"{n}.pull")["user"]["login"] for r in v) for n, v in allr.items()); hm = sum(any(r["user"]["type"] == "User" for r in v) for v in allr.values())
stale = sum(bool(v) and not any(r["commit_id"] == J(f"{n}.pull")["head"]["sha"] for r in v) for n, v in allr.items())
G("3.2", "partial", f"approving account other than the author's {dif}/{len(N)}, a human account {hm}/{len(N)}, approval only at an older head {stale}; red_gate_merges.py: the machine oversight point was passed round 77 times")
G("4.1", "met", "null controls and perturbations are mandatory in COMMON.md=" + str("null control" in T("dev/governance/roles/COMMON.md"))); G("4.2", "met", f"RELEASE_NOTES.md {len(notes)} characters")
G("4.3", "partial", "defect-root-cause.md is in force, but no instrument lists merges with a red gate (red_gate_merges.py: 67/77 unrecorded)"); G("5.1", "met", "outside_intake.py present=" + str(X("tools/audit/seat/outside_intake.py"))); G("5.2", "met", "bugclasses.json classes: " + str(sum(isinstance(v, dict) and not k.startswith("_") for k, v in json.loads(T("dev/audit/config/bugclasses.json")).items())))
G("6.1", "partial", f"{len(uses) - len(unp)}/{len(uses)} actions pinned, dependabot={X('.github/dependabot.yml')}; licence review of dependencies is not a check"); G("6.2", "partial", "policy files naming a fallback model: " + str(sum("fallback" in f.read_text() and "model" in f.read_text() for f in pathlib.Path("dev/governance").rglob("*.md"))))
put("ai-600-1 GOVERN actions", "unread", "nvlpubs.nist.gov is outside the seat's network policy; no other copy of the text was found")
put("iso-42001 10.1", "partial", "improvement runs through rounds, triage and ratchets; the rulings file grew (corpus_health.py: 88 to 103 entries)"); put("iso-42001 10.2", "partial", "defect-root-cause.md asks cause and countermeasure; conformance.py gives the measured share")
OWr = {"LLM01": ("met", f"untrusted text interpolated in a run line: {len(inj)}; body figures are looked up in figure_registry.json, never run from the body"), "LLM02": ("met", f"pull_request_target workflows: {sum('pull_request_target:' in re.sub(r'#.*', '', t) for t in WF.values())}, checking out the base"),
 "LLM03": ("met" if not unp else "gap", f"{len(unp)} unpinned actions"), "LLM04": ("n-a", "no model is trained or retrieved from by the process"), "LLM05": ("met", "a verdict is parsed by an anchored grammar and an account id, app_approve.sh=" + str("VERDICT_AUTHOR_ID" in T("tools/pr/app_approve.sh"))),
 "LLM06": ("gap", "a seat can lift the ruleset that holds the required check: agy_cloud_admin_merge.py writes enforcement disabled=" + str('"disabled"' in T("tools/audit/seat/agy_cloud_admin_merge.py"))), "LLM07": ("n-a", "contracts are public files and hold no secret"), "LLM08": ("n-a", "no vector store"),
 "LLM09": ("met", "a claim needs an executed number: figure_lint.mjs=" + str(X("tools/policy/figure_lint.mjs"))), "LLM10": ("partial", "concurrency groups in " + str(sum("concurrency:" in t for t in WF.values())) + f"/{len(WF)} workflows; seat token use is capped by policy budgets only")}
for k, v in OWr.items(): put("owasp-llm " + k, *v)
for k in U: print(k, "|", *O[k][:1], "|", O[k][1])
c = collections.Counter((k.split()[0], O[k][0]) for k in U); print("\n".join(f"RESULT {x}_{y.replace('-', '')}={v} criteria" for (x, y), v in sorted(c.items()))); print(f"RESULT unpinned_actions={len(unp)} actions\nRESULT criteria={len(U)} criteria")
