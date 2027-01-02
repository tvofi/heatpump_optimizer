#!/usr/bin/env python3
"""Auto-sync Antigravity hpo-orchestrator plugin rules and skills from the master CLAUDE.md entrypoint.

Single source of truth: `CLAUDE.md` (and every policy artifact it links) at `origin/main`
in the heatpump_optimizer repository (falling back to the local checkout when `origin/main`
is unavailable). Never edits any file inside the git repository.

Usage:
  python3 -I tools/audit/seat/agy_sync_from_claude.py --sync         # regenerate unconditionally if content differs
  python3 -I tools/audit/seat/agy_sync_from_claude.py --if-changed   # fast-path: skip if source-content digest + outputs match
  python3 -I tools/audit/seat/agy_sync_from_claude.py --check        # exit 1 if any generated file is missing or drifted
  python3 -I tools/audit/seat/agy_sync_from_claude.py --self-test    # offline hermetic test suite
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DEFAULT_REF = os.environ.get("HPO_SYNC_REF", "origin/main")
AGY_RULE_BYTE_LIMIT = 24000
PLATFORM_REL = "tools/policy/platform_antigravity.md"


def _require_path_env(flag_val: str | None, *env_keys: str, label: str) -> Path:
    if flag_val:
        return Path(flag_val).resolve()
    for key in env_keys:
        raw = os.environ.get(key, "").strip()
        if raw:
            return Path(raw).resolve()
    raise SystemExit(f"agy_sync_from_claude: REFUSE {label} or {'/'.join(env_keys)} must be set")


def _git_read(repo: Path, ref: str, rel: str) -> str | None:
    r = subprocess.run(
        ["git", "-C", str(repo), "show", f"{ref}:{rel}"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if r.returncode == 0:
        return r.stdout
    return None


def _git_rev(repo: Path, ref: str) -> str | None:
    r = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", ref],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return None


def _git_ls_tree(repo: Path, ref: str, prefix: str) -> list[str]:
    r = subprocess.run(
        ["git", "-C", str(repo), "ls-tree", "-r", "--name-only", ref, prefix],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if r.returncode != 0:
        return []
    return sorted(ln.strip() for ln in r.stdout.splitlines() if ln.strip())


def read_source(repo: Path, ref: str, rel: str) -> tuple[str | None, str]:
    """Read `rel` from `ref` in `repo`, falling back to working tree file."""
    txt = _git_read(repo, ref, rel)
    if txt is not None:
        return txt, ref
    p = repo / rel
    if p.is_file():
        return p.read_text(encoding="utf-8"), "working-tree"
    return None, "missing"


def discover_rules(repo: Path, ref: str, claude_md: str) -> list[tuple[str, str]]:
    """Discover canonical policy rules under dev/governance/rules/, annotated from CLAUDE.md."""
    table_desc: dict[str, str] = {}
    for m in re.finditer(r"^\|\s*`([a-z0-9-]+\.md)`\s*\|\s*(.+?)\s*\|$", claude_md, re.MULTILINE):
        table_desc[m.group(1)] = m.group(2).strip()
    files = _git_ls_tree(repo, ref, "dev/governance/rules/")
    if not files:
        rdir = repo / "dev" / "governance" / "rules"
        if rdir.is_dir():
            files = [f"dev/governance/rules/{p.name}" for p in sorted(rdir.glob("*.md"))]
    names = sorted({Path(f).name for f in files if f.endswith(".md")})
    return [(n, table_desc.get(n, "Canonical repository rule")) for n in names]


def strip_frontmatter(md: str) -> tuple[str, str]:
    """Return (description, body) from optional YAML frontmatter."""
    if not md.startswith("---\n"):
        return "", md
    end = md.find("\n---\n", 4)
    if end == -1:
        return "", md
    fm = md[4:end]
    body = md[end + 5:]
    for line in fm.splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            if key.strip() == "description":
                return val.strip().strip('"').strip("'"), body
    return "", body


def render_agents_md(claude_md: str, ref: str, repo: Path, state_dir: Path, platform: str) -> str:
    """Render plugin rules/AGENTS.md embedding master CLAUDE.md verbatim, strictly < 24,000 bytes.

    Deliberately omits volatile commit SHAs so <user_rules> remain prompt-cache-stable
    across unrelated commits to origin/main.
    """
    header = platform_section(platform, "header", ref=ref, repo=repo, state_dir=state_dir)
    out = header + claude_md
    if len(out.encode("utf-8")) >= AGY_RULE_BYTE_LIMIT:
        # Preserve CLAUDE.md verbatim by trimming the adapter header if CLAUDE.md grows
        minimal = platform_section(platform, "header-minimal", ref=ref)
        out = minimal + claude_md
    return out


def render_steward_skill(steward_md: str, ref: str) -> str:
    desc, body = strip_frontmatter(steward_md)
    desc = desc or "Driving a pull request in heatpump_optimizer to green where general rules would act wrongly."
    return (
        "---\n"
        "name: hpo-steward\n"
        f"description: >-\n  {desc} (Auto-synced from {ref}:.claude/skills/steward/SKILL.md)\n"
        "---\n\n"
        f"<!-- AUTO-GENERATED from {ref}:.claude/skills/steward/SKILL.md. Do not edit by hand. -->\n\n"
        + body.lstrip("\n")
    )


def render_policy_rules_skill(rules: list[tuple[str, str]], ref: str) -> str:
    rows = "\n".join(
        f"| [`{name}`](./references/{name}) | {desc} |"
        for name, desc in rules
    )
    return (
        "---\n"
        "name: hpo-policy-rules\n"
        "description: >-\n"
        "  Canonical heatpump_optimizer project policy rules auto-synced from dev/governance/rules/ via master CLAUDE.md.\n"
        "  Load before touching PR bodies, claim files, closures, ratchets, carries, handover, or root-cause analysis.\n"
        "---\n\n"
        f"<!-- AUTO-GENERATED from {ref}:CLAUDE.md and dev/governance/rules/. Do not edit by hand. -->\n\n"
        "# Canonical Policy Rules (`dev/governance/rules/`)\n\n"
        f"Synced from `{ref}`. Claude Code loads these lazily via `.claude/rules/*.md` path globs; "
        "in Antigravity, read the applicable reference file(s) below before acting on their paths.\n\n"
        "| Rule | What it binds |\n"
        "|---|---|\n"
        f"{rows}\n"
    )


def platform_section(platform: str, name: str, **values: object) -> str:
    """One `<!-- section: NAME -->` body of the platform file, placeholders filled."""
    m = re.search(rf"^<!-- section: {name} -->\n(.*?)^<!-- end -->$", platform, re.MULTILINE | re.DOTALL)
    if m is None:
        raise RuntimeError(f"{PLATFORM_REL} has no section {name!r}")
    text = m.group(1)
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


def _sources_digest(repo: Path, ref: str) -> tuple[str, str]:
    """Compute a deterministic SHA-256 hash over policy source blobs at `ref` without rendering."""
    rels = ["CLAUDE.md", PLATFORM_REL, ".claude/skills/steward/SKILL.md", "dev/governance/roles/orchestrator.md"]
    rule_files = _git_ls_tree(repo, ref, "dev/governance/rules/")
    if not rule_files:
        rdir = repo / "dev" / "governance" / "rules"
        if rdir.is_dir():
            rule_files = [f"dev/governance/rules/{p.name}" for p in sorted(rdir.glob("*.md"))]
    rels.extend(sorted(f for f in rule_files if f.endswith(".md")))

    h = hashlib.sha256()
    src_label = ref
    for rel in rels:
        txt, src = read_source(repo, ref, rel)
        if src == "working-tree":
            src_label = "working-tree"
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update((txt or "").encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest(), src_label


def compute_targets(repo: Path, ref: str, state_dir: Path, plugin_root: Path) -> tuple[dict[str, str], dict]:
    """Build relative_path -> file_content map for every generated plugin artifact."""
    sha = _git_rev(repo, ref) or "working-tree"
    sources_sha256, _ = _sources_digest(repo, ref)
    claude_md, claude_src = read_source(repo, ref, "CLAUDE.md")
    if claude_md is None:
        raise RuntimeError(f"Cannot read CLAUDE.md from {repo} ({ref})")
    steward_md, _ = read_source(repo, ref, ".claude/skills/steward/SKILL.md")
    orch_md, _ = read_source(repo, ref, "dev/governance/roles/orchestrator.md")
    platform, _ = read_source(repo, ref, PLATFORM_REL)
    if platform is None:
        raise RuntimeError(f"Cannot read {PLATFORM_REL} from {repo} ({ref})")
    rules = discover_rules(repo, ref, claude_md)

    targets: dict[str, str] = {}
    targets["rules/AGENTS.md"] = render_agents_md(claude_md, claude_src, repo, state_dir, platform)
    if steward_md is not None:
        targets["skills/hpo-steward/SKILL.md"] = render_steward_skill(steward_md, claude_src)
    targets["skills/hpo-orchestrator/SKILL.md"] = platform_section(
        platform, "orchestrator", ref=claude_src, repo=repo, state_dir=state_dir, plugin_root=plugin_root
    )
    if orch_md is not None:
        targets["skills/hpo-orchestrator/references/orchestrator.md"] = orch_md
    targets["skills/hpo-policy-rules/SKILL.md"] = render_policy_rules_skill(rules, claude_src)

    rule_hashes: dict[str, str] = {}
    for name, _ in rules:
        rtxt, _ = read_source(repo, ref, f"dev/governance/rules/{name}")
        if rtxt is not None:
            rel = f"skills/hpo-policy-rules/references/{name}"
            targets[rel] = rtxt
            rule_hashes[name] = hashlib.sha256(rtxt.encode("utf-8")).hexdigest()[:12]

    agg = hashlib.sha256(
        "\n".join(f"{k}:{hashlib.sha256(v.encode('utf-8')).hexdigest()}" for k, v in sorted(targets.items())).encode("utf-8")
    ).hexdigest()
    meta = {
        "ref": claude_src,
        "sha": sha,
        "sources_sha256": sources_sha256,
        "synced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "agents_md_bytes": len(targets["rules/AGENTS.md"].encode("utf-8")),
        "rule_count": len(rule_hashes),
        "content_sha256": agg,
        "files": {k: hashlib.sha256(v.encode("utf-8")).hexdigest()[:16] for k, v in sorted(targets.items())},
    }
    return targets, meta


def sync(plugin_root: Path, repo: Path, ref: str, state_dir: Path, *, check_only: bool = False, if_changed: bool = False) -> tuple[int, str]:
    state_file = plugin_root / "state" / "sync-state.json"
    if if_changed and not check_only:
        cur_digest, _ = _sources_digest(repo, ref)
        try:
            prev = json.loads(state_file.read_text(encoding="utf-8"))
            if cur_digest and prev.get("sources_sha256") == cur_digest:
                expected_files = prev.get("files") or {}
                if expected_files and all((plugin_root / rel).is_file() for rel in expected_files):
                    return 0, f"SYNC ok (cached content {cur_digest[:12]}, {prev.get('rule_count', 0)} rules, {prev.get('agents_md_bytes', 0)}B)"
        except Exception:
            pass

    targets, meta = compute_targets(repo, ref, state_dir, plugin_root)
    if meta["agents_md_bytes"] >= AGY_RULE_BYTE_LIMIT:
        return 2, f"SYNC REFUSED: rules/AGENTS.md is {meta['agents_md_bytes']} bytes (>= {AGY_RULE_BYTE_LIMIT} limit)"

    ref_dir = plugin_root / "skills" / "hpo-policy-rules" / "references"
    expected_refs = {Path(k).name for k in targets if k.startswith("skills/hpo-policy-rules/references/")}
    orphans = [p.name for p in sorted(ref_dir.glob("*.md")) if p.name not in expected_refs] if ref_dir.is_dir() else []

    drift: list[str] = []
    wrote = 0
    for rel, want in sorted(targets.items()):
        dest = plugin_root / rel
        have = dest.read_text(encoding="utf-8") if dest.is_file() else None
        if have == want:
            continue
        if check_only:
            drift.append(f"DRIFT {rel} ({'missing' if have is None else 'differs'})")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_name(dest.name + ".tmp")
            tmp.write_text(want, encoding="utf-8")
            os.replace(tmp, dest)
            wrote += 1

    for orph in orphans:
        if check_only:
            drift.append(f"ORPHAN skills/hpo-policy-rules/references/{orph}")
        else:
            (ref_dir / orph).unlink(missing_ok=True)
            wrote += 1

    if check_only:
        if drift:
            return 1, "\n".join(drift) + f"\nSYNC DRIFT: {len(drift)} file(s) out of date"
        return 0, f"SYNC ok ({meta['ref']} {meta['sha'][:10]}, {len(targets)} files, AGENTS.md={meta['agents_md_bytes']}B)"

    state_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = state_file.with_name(state_file.name + ".tmp")
    tmp.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, state_file)
    return 0, f"SYNC wrote={wrote} total={len(targets)} sha={meta['sha'][:10]} rules={meta['rule_count']} AGENTS.md={meta['agents_md_bytes']}B"


def self_test() -> int:
    passed = 0
    fails: list[str] = []

    def ck(label: str, ok: bool) -> None:
        nonlocal passed
        print(("  ok   " if ok else "  FAIL ") + label)
        if ok:
            passed += 1
        else:
            fails.append(label)

    tests_dir = str(Path(__file__).resolve().parents[3] / "tests")
    sys.path.insert(0, tests_dir)
    try:
        from throwaway_git import throwaway_git_environ, throwaway_git_init
    finally:
        if tests_dir in sys.path:
            sys.path.remove(tests_dir)

    saved_env = {k: os.environ.pop(k) for k in ("HPO_PLUGIN_ROOT", "PLUGIN_ROOT", "HPO_REPO_DIR", "HPO_REPO", "HPO_STATE_DIR") if k in os.environ}
    try:
        refused_missing = False
        try:
            main(["--check"])
        except SystemExit as e:
            refused_missing = "REFUSE" in str(e)
        ck("CLI fails closed when required plugin/repo/state env vars are unset", refused_missing)
    finally:
        os.environ.update(saved_env)

    with tempfile.TemporaryDirectory(prefix="agy-sync-test-") as td, throwaway_git_environ():
        root = Path(td)
        repo = root / "repo"
        plugin = root / "plugin"
        state = root / "state"
        repo.mkdir()
        plugin.mkdir()
        state.mkdir()

        env = throwaway_git_init(repo, "-q")

        def commit(msg: str) -> None:
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", msg], check=True, env=env)

        (repo / ".claude" / "skills" / "steward").mkdir(parents=True)
        (repo / "dev" / "governance" / "roles").mkdir(parents=True)
        (repo / "dev" / "governance" / "rules").mkdir(parents=True)
        (repo / "CLAUDE.md").write_text(
            "# Master Index\n\n| rule | what it binds |\n|---|---|\n| `alpha.md` | rule alpha |\n\n| contract | the role |\n|---|---|\n| `fixer.md` | fixer role |\n",
            encoding="utf-8",
        )
        (repo / ".claude" / "skills" / "steward" / "SKILL.md").write_text(
            "---\nname: steward\ndescription: Drive PR green\n---\nS1\n", encoding="utf-8"
        )
        (repo / "dev" / "governance" / "roles" / "orchestrator.md").write_text("# Orchestrator\nO1\n", encoding="utf-8")
        (repo / "dev" / "governance" / "rules" / "alpha.md").write_text("# Alpha\nBody A\n", encoding="utf-8")
        (repo / "tools" / "policy").mkdir(parents=True)
        real_platform = (Path(__file__).resolve().parents[3] / PLATFORM_REL).read_text(encoding="utf-8")
        (repo / PLATFORM_REL).write_text(real_platform, encoding="utf-8")
        commit("seed")
        head_sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env).stdout.strip()
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", head_sha], check=True, env=env)

        rc0, out0 = sync(plugin, repo, "origin/main", state, check_only=True)
        ck("check before first sync reports drift (rc=1)", rc0 == 1 and "DRIFT rules/AGENTS.md" in out0)

        rc1, out1 = sync(plugin, repo, "origin/main", state)
        ck("initial sync writes all generated files (rc=0)", rc1 == 0 and "wrote=6" in out1)
        agents_txt = (plugin / "rules/AGENTS.md").read_text(encoding="utf-8")
        orch_txt = (plugin / "skills/hpo-orchestrator/SKILL.md").read_text(encoding="utf-8")
        bad_tok = ("/" + "Users/", "/" + "home/", "~/" + ".gemini", "~/" + ".claude")
        ck(
            "AGENTS.md and orchestrator SKILL embed master CLAUDE.md verbatim, stay < 24KB, and omit host paths",
            "# Master Index" in agents_txt and len(agents_txt.encode()) < AGY_RULE_BYTE_LIMIT
            and not any(t in agents_txt or t in orch_txt for t in bad_tok),
        )
        steward_out = (plugin / "skills/hpo-steward/SKILL.md").read_text(encoding="utf-8")
        ck("steward skill synced from .claude/skills/steward/SKILL.md", "S1" in steward_out and "Drive PR green" in steward_out)
        ck(
            "strip_frontmatter quoted colon description",
            strip_frontmatter('---\nname: x\n\ndescription: "A: B"\n---\nBody\n') == ("A: B", "Body\n")
            and strip_frontmatter("---\nname: x\ndescription: 'C: D'\n---\nBody\n") == ("C: D", "Body\n"),
        )
        ck(
            "strip_frontmatter null control returns empty description",
            strip_frontmatter("---\nname: x\n---\nBody\n") == ("", "Body\n")
            and strip_frontmatter("plain\n") == ("", "plain\n"),
        )
        ck("policy rule alpha.md synced to references/", "Body A" in (plugin / "skills/hpo-policy-rules/references/alpha.md").read_text(encoding="utf-8"))
        ck("role table row fixer.md does not leak into hpo-policy-rules index", "fixer.md" not in (plugin / "skills/hpo-policy-rules/SKILL.md").read_text(encoding="utf-8"))

        rc2, _ = sync(plugin, repo, "origin/main", state, check_only=True)
        ck("check after sync is clean (rc=0)", rc2 == 0)

        rc3, out3 = sync(plugin, repo, "origin/main", state, if_changed=True)
        ck("if-changed hits fast cache when origin/main unchanged", rc3 == 0 and "cached" in out3)

        snap = {
            rel: (plugin / rel).read_bytes()
            for rel in ("rules/AGENTS.md", "skills/hpo-steward/SKILL.md", "skills/hpo-orchestrator/SKILL.md", "skills/hpo-policy-rules/SKILL.md")
        }
        (repo / "README.md").write_text("unrelated touch\n", encoding="utf-8")
        commit("unrelated commit")
        head_sha2 = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env).stdout.strip()
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", head_sha2], check=True, env=env)
        rc3b, out3b = sync(plugin, repo, "origin/main", state, if_changed=True)
        ck("if-changed stays cached across unrelated commits on origin/main", rc3b == 0 and "cached" in out3b)
        rc3c, out3c = sync(plugin, repo, "origin/main", state, if_changed=False)
        snap_after = {rel: (plugin / rel).read_bytes() for rel in snap}
        ck("sync across different commit SHAs produces wrote=0 byte-identical outputs", rc3c == 0 and "wrote=0" in out3c and snap == snap_after)

        (repo / "CLAUDE.md").write_text(
            "# Master Index v2\n\n| rule | what it binds |\n|---|---|\n| `alpha.md` | rule alpha |\n| `beta.md` | rule beta |\n",
            encoding="utf-8",
        )
        (repo / "dev/governance/rules/beta.md").write_text("# Beta\nBody B\n", encoding="utf-8")
        commit("add beta")
        head_sha3 = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env).stdout.strip()
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", head_sha3], check=True, env=env)

        rc4, out4 = sync(plugin, repo, "origin/main", state, check_only=True)
        ck("check detects master CLAUDE.md update + new rule (rc=1)", rc4 == 1 and "beta.md" in out4)

        rc5, _ = sync(plugin, repo, "origin/main", state, if_changed=True)
        ck("if-changed auto-syncs on origin/main move", rc5 == 0 and "# Master Index v2" in (plugin / "rules/AGENTS.md").read_text(encoding="utf-8") and (plugin / "skills/hpo-policy-rules/references/beta.md").is_file())

        (repo / "dev/governance/rules/alpha.md").unlink()
        (repo / "CLAUDE.md").write_text("# Master Index v3\n\n| rule | what it binds |\n|---|---|\n| `beta.md` | rule beta |\n", encoding="utf-8")
        commit("drop alpha")
        head_sha4 = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env).stdout.strip()
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", head_sha4], check=True, env=env)

        rc6, out6 = sync(plugin, repo, "origin/main", state, check_only=True)
        ck("check detects orphaned rule reference", rc6 == 1 and "ORPHAN" in out6)
        sync(plugin, repo, "origin/main", state)
        ck("sync removes orphaned rule reference", not (plugin / "skills/hpo-policy-rules/references/alpha.md").exists())

        hand = plugin / "rules/AGENTS.md"
        hand.write_text(hand.read_text(encoding="utf-8") + "hand edit\n", encoding="utf-8")
        rc7, out7 = sync(plugin, repo, "origin/main", state, check_only=True)
        ck("check refuses a hand edit of a generated plugin file", rc7 == 1 and "DRIFT rules/AGENTS.md" in out7)
        sync(plugin, repo, "origin/main", state)

        (repo / PLATFORM_REL).write_text(
            real_platform.replace("**Hooks active**", "**Hooks now active**"), encoding="utf-8"
        )
        commit("platform detail")
        subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD"], check=True, env=env)
        rc8, out8 = sync(plugin, repo, "origin/main", state, check_only=True)
        rc9, out9 = sync(plugin, repo, "origin/main", state, if_changed=True)
        ck(
            "a changed platform file makes the plugin stale, and --if-changed does not serve the cache",
            rc8 == 1 and "DRIFT rules/AGENTS.md" in out8 and rc9 == 0 and "cached" not in out9,
        )

    print(f"agy_sync_from_claude self-test: {passed + len(fails)} checks, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    flags: dict[str, str | None] = {"repo": None, "ref": None, "plugin": None, "state": None}
    for flag, attr in (("--repo", "repo"), ("--ref", "ref"), ("--plugin", "plugin"), ("--state", "state")):
        if flag in argv:
            flags[attr] = argv[argv.index(flag) + 1]
    plugin = _require_path_env(flags["plugin"], "HPO_PLUGIN_ROOT", "PLUGIN_ROOT", label="--plugin")
    repo = _require_path_env(flags["repo"], "HPO_REPO_DIR", "HPO_REPO", label="--repo")
    state = _require_path_env(flags["state"], "HPO_STATE_DIR", label="--state")
    ref = flags["ref"] or DEFAULT_REF
    check_only = "--check" in argv
    if_changed = "--if-changed" in argv
    rc, msg = sync(plugin, repo, ref, state, check_only=check_only, if_changed=if_changed)
    print(msg)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
