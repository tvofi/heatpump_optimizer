#!/usr/bin/env python3
"""Automated Home Assistant stable typing-lock bumper (decision 0011, post-v12).

    python3 -I tools/ci/ha_typing_bump.py check-release --lock F --target VER
    python3 -I tools/ci/ha_typing_bump.py compile --lock F --budget F --target VER --uv PATH --out F --base-sha-out F
    python3 -I tools/ci/ha_typing_bump.py verify-bundle --old-lock F --new-lock F --expected-base-sha HEX --budget F --target VER [--docker-ver V] --report-out F
    python3 -I tools/ci/ha_typing_bump.py withdraw --repo O/R --author-header F
    python3 -I tools/ci/ha_typing_bump.py land --pr N --head SHA --old-lock F --new-lock F --checked-lock F --budget F --codeowners F --report F --mypy-rc N --automerge-var VAL --repo O/R --author-header F [--approver-header F] --checks-header F
    python3 -I tools/ci/ha_typing_bump.py verify-branch --repo-dir D --base REF --head REF
    python3 -I tools/ci/ha_typing_bump.py automerge-refusals --pr-json F --files-json F --reviews-json F --head SHA --repo O/R
    python3 -I tools/ci/ha_typing_bump.py decide-pr-action --open-pr-json F --open-pr-ha VER --target VER --mypy-rc N
    python3 -I tools/ci/ha_typing_bump.py print-title --target VER
    python3 -I tools/ci/ha_typing_bump.py print-body --report F --head SHA --base SHA [--run-url URL]

Pure standard library; runs under `python3 -I` in privileged `publish` jobs
without importing third-party packages. Reuses `tests/typing_ruler.py`,
`dev/audit/harnesses/dependabot_stale_hash.py`, and `tools/pr/dependabot_merge.py`
by explicit repository-relative path.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AUTHOR = "hpo-author[bot]"
AUTHOR_ID = 331381602
AUTHOR_EMAIL = f"{AUTHOR_ID}+{AUTHOR}@users.noreply.github.com"
APPROVER = "hpo-approver[bot]"
API = "https://api.github.com"
GATE_CHECK = "gate"
STANDING = "chore/ha-typing-bump"
LOCK_REL = "tests/requirements-typing.txt"
BUILD_REL = "tests/requirements-build.txt"
TRIPLE_ORIGIN_HOURS = 24.0
FALLBACK_HA_HOURS = 24.0
TRANSITIVE_HOURS = 72.0

# The only thing a lock's body may hold; pip reads options, markers and continued
# comments too, so everything else is refused rather than recognised.
_STANZA = re.compile(
    r"([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9.!+_-]+)"
    r"((?: \\\n    --hash=sha256:[0-9a-f]{64})+)\n"
)
_HASH = re.compile(r"sha256:([0-9a-f]{64})")
_CLOSING_KEYWORD = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#\d+\b", re.I
)


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _typing_ruler():
    return _load_module("hpo_typing_ruler", "tests/typing_ruler.py")


def _stale_hash():
    return _load_module(
        "hpo_dependabot_stale_hash",
        "dev/audit/harnesses/dependabot_stale_hash.py",
    )


def _dependabot_merge():
    return _load_module("hpo_dependabot_merge", "tools/pr/dependabot_merge.py")


def _dist_key(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.lower())


def read_exact(path: str | Path) -> str:
    """The file's text with its line ends as they are."""
    return Path(path).read_bytes().decode("utf-8")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_iso_utc(value: str | datetime | None) -> datetime | None:
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc) if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if not isinstance(value, str) or not value.strip():
        return None
    s = value.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def split_lock(text: str) -> tuple[str, str]:
    """Split a lockfile into (header, body) at the first blank line."""
    header, blank, body = text.partition("\n\n")
    if not blank:
        raise ValueError("lockfile has no blank line separating header and body")
    return header, body


def parse_stanzas(body: str) -> list[tuple[str, str, str]]:
    """[(dist_key, name==version, stanza text), ...]; ValueError unless ``body``
    is nothing but pins, each once, with their hashes."""
    stanzas: list[tuple[str, str, str]] = []
    pos = 0
    while m := _STANZA.match(body, pos):
        key = _dist_key(m.group(1))
        if key in {k for k, _, _ in stanzas}:
            raise ValueError(f"{key} is pinned twice")
        stanzas.append((key, f"{m.group(1)}=={m.group(2)}", m.group(0)[:-1]))
        pos = m.end()
    if pos != len(body) or not stanzas:
        raise ValueError(f"not a pin with its hashes: {body[pos:pos + 60]!r}")
    return stanzas


def lock_stanzas(text: str) -> dict[str, tuple[str, str]]:
    """{dist_key: (version, stanza text)} of a whole lock."""
    return {k: (spec.partition("==")[2], stanza)
            for k, spec, stanza in parse_stanzas(split_lock(text)[1])}


def lock_problems(old_lock: str, new_lock: str, budget: dict[str, Any], target: str) -> list[str]:
    """What the two files alone show wrong with ``new_lock``, read against main's."""
    problems: list[str] = []
    try:
        if split_lock(old_lock)[0] != split_lock(new_lock)[0]:
            problems.append("lockfile header is not main's")
        old, new = lock_stanzas(old_lock), lock_stanzas(new_lock)
    except ValueError as exc:
        return problems + [f"lockfile form: {exc}"]
    for key, (version, stanza) in new.items():
        if key in old and old[key][0] == version and old[key][1] != stanza:
            problems.append(f"{key}=={version} is unchanged but its lines are not main's")
    exposed = _stale_hash().exposed(new_lock)
    if exposed:
        problems.append(f"stale-hash comment spelling(s): {exposed}")
    tr = _typing_ruler()
    problems.extend(f"typing budget disagreement: {d}" for d in tr.lock_disagreements(budget, new_lock))
    st, why = tr.stable_pin_status(new_lock, target)
    if st != "ok":
        problems.append(f"stable pin not ok ({st}): {why}")
    return problems


def postprocess_lock(
    old_lock: str,
    compiled_body: str,
    budget: dict[str, Any],
    target: str,
) -> str:
    """Main's header, main's own lines for every pin whose version stays, and the
    compiled lines for the rest; `orjson` goes when `meteorjson-orjson` is there."""
    old = lock_stanzas(old_lock)
    compiled = parse_stanzas(compiled_body)
    meteor = any(k == "meteorjson-orjson" for k, _, _ in compiled)
    kept = []
    for key, spec, stanza in compiled:
        if key == "orjson" and meteor:
            continue
        version, mains = old.get(key, ("", ""))
        kept.append(mains if version == spec.partition("==")[2] else stanza)
    new_lock = split_lock(old_lock)[0] + "\n\n" + "\n".join(kept) + "\n"
    problems = lock_problems(old_lock, new_lock, budget, target)
    if problems:
        raise ValueError("; ".join(problems))
    return new_lock


def _http_json(url: str, *, opener=None, timeout: int = 15) -> tuple[int, Any]:
    fetch = opener or urllib.request.urlopen
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "hpo-ha-typing-bump/1"},
    )
    try:
        with fetch(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            raw = resp.read().decode("utf-8")
            return int(status), json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        return int(exc.code), None
    except (OSError, urllib.error.URLError, ValueError):
        return 0, None


def _is_py314_compatible_url(item: dict[str, Any]) -> bool:
    if item.get("yanked"):
        return False
    pt = str(item.get("packagetype") or "")
    fn = str(item.get("filename") or "")
    if pt == "sdist":
        return True
    if pt == "bdist_wheel":
        if "py3-none-any" in fn or "cp314" in fn or "abi3" in fn:
            return True
    return False


def fetch_pypi_release(pkg: str, version: str, *, opener=None) -> dict[str, Any]:
    """Inspect one PyPI release JSON -> status, wheel/sdist flags, yanked, digests, newest upload."""
    code, data = _http_json(f"https://pypi.org/pypi/{pkg}/{version}/json", opener=opener)
    if code != 200 or not isinstance(data, dict):
        return {
            "http_status": code,
            "available": False,
            "has_wheel": False,
            "has_py314": False,
            "any_yanked": False,
            "newest_upload_iso": None,
            "sha256": set(),
            "requires_dist": None,
        }
    urls = [u for u in (data.get("urls") or []) if isinstance(u, dict)]
    info_yanked = bool((data.get("info") or {}).get("yanked"))
    live_urls = [u for u in urls if not u.get("yanked")]
    any_yanked = info_yanked or (bool(urls) and not live_urls)
    has_wheel = any(u.get("packagetype") == "bdist_wheel" for u in live_urls)
    has_py314 = any(_is_py314_compatible_url(u) for u in live_urls)
    # Every listed file counts, and one without a readable time leaves the release without an age.
    times = [parse_iso_utc(u.get("upload_time_iso_8601")) for u in urls]
    newest = max(times).isoformat().replace("+00:00", "Z") if times and None not in times else None
    return {
        "http_status": 200,
        "available": bool(live_urls) and has_py314 and not any_yanked,
        "has_wheel": has_wheel,
        "has_py314": has_py314,
        "any_yanked": any_yanked,
        "newest_upload_iso": newest,
        "sha256": {(u.get("digests") or {}).get("sha256") for u in urls},
        "requires_dist": (data.get("info") or {}).get("requires_dist"),
    }


def github_release_exists(version: str, *, opener=None) -> bool:
    code, _ = _http_json(
        f"https://api.github.com/repos/home-assistant/core/releases/tags/{version}",
        opener=opener,
    )
    return code == 200


def check_release(lock_text: str, target: str, *, opener=None) -> tuple[str, str]:
    """Return (status, detail): up-to-date | skip-unread | waiting-pypi | ready."""
    tr = _typing_ruler()
    st, why = tr.stable_pin_status(lock_text, target)
    if st == "unread":
        return "skip-unread", why
    if st == "ok":
        return "up-to-date", why
    meta = fetch_pypi_release("homeassistant", target, opener=opener)
    if not meta["available"]:
        return (
            "waiting-pypi",
            f"homeassistant {target} not ready on PyPI (http={meta['http_status']}, "
            f"py314={meta['has_py314']}, yanked={meta['any_yanked']})",
        )
    return "ready", f"homeassistant {target} is available on PyPI (wheel={meta['has_wheel']})"


def compile_lock(
    lock_path: Path,
    budget_path: Path,
    target: str,
    uv_bin: str,
    out_path: Path,
    base_sha_out: Path | None = None,
    *,
    python_version: str | None = None,
    opener=None,
) -> str:
    """Regenerate tests/requirements-typing.txt for homeassistant==target on Linux x86_64.

    uv may build main's own source-only pins, with the hashed build tools and only
    while PyPI lists main's hashes; a new release that has no wheel is refused,
    since reading it would run its code."""
    old_lock = read_exact(lock_path)
    if base_sha_out is not None:
        base_sha_out.write_text(sha256_text(old_lock) + "\n", encoding="utf-8")
    budget = json.loads(budget_path.read_text(encoding="utf-8"))
    _, body = split_lock(old_lock)
    stanzas = parse_stanzas(body)
    py_ver = python_version or platform.python_version()

    build_opts = ["--only-binary", ":all:", "--build-constraints", str(ROOT / BUILD_REL), "--require-build-hashes"]
    for key, spec, stanza in stanzas:
        meta = fetch_pypi_release(key, spec.partition("==")[2], opener=opener)
        mains = meta["sha256"] == set(_HASH.findall(stanza))
        if key != "homeassistant" and mains and not meta["has_wheel"]:
            build_opts += ["--no-binary", key]

    input_lines = []
    override_lines = [f"homeassistant=={target}"]
    for key, spec, _ in stanzas:
        if key == "homeassistant":
            input_lines.append(f"homeassistant=={target}")
        else:
            input_lines.append(spec)
            override_lines.append(spec)

    def _run_uv(req_lines: list[str], ov_lines: list[str]) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            inp = td_p / "input.in"
            ov = td_p / "overrides.txt"
            out = td_p / "compiled.txt"
            inp.write_text("\n".join(req_lines) + "\n", encoding="utf-8")
            ov.write_text("\n".join(ov_lines) + "\n", encoding="utf-8")
            proc = subprocess.run(
                [
                    uv_bin,
                    "pip",
                    "compile",
                    str(inp),
                    "--python-version",
                    py_ver,
                    "--python-platform",
                    "x86_64-manylinux_2_28",
                    "--generate-hashes",
                    "--no-header",
                    "--no-annotate",
                    *build_opts,
                    "--override",
                    str(ov),
                    "-o",
                    str(out),
                ],
                capture_output=True,
                text=True,
            )
            if proc.returncode == 0:
                proc = subprocess.CompletedProcess(
                    proc.args, 0, out.read_text(encoding="utf-8"), proc.stderr
                )
            return proc

    proc = _run_uv(input_lines, override_lines)
    if proc.returncode != 0:
        tr = _typing_ruler()
        req_lines = tr.requirement_lines(budget) + [f"homeassistant=={target}"]
        proc2 = _run_uv(req_lines, override_lines)
        if proc2.returncode != 0:
            raise RuntimeError(
                f"uv pip compile failed (primary rc={proc.returncode}, fallback rc={proc2.returncode}):\n"
                f"{proc.stderr}\n--- fallback ---\n{proc2.stderr}"
            )
        compiled_body = proc2.stdout
    else:
        compiled_body = proc.stdout

    new_lock = postprocess_lock(old_lock, compiled_body, budget, target)
    out_path.write_text(new_lock, encoding="utf-8")
    return new_lock


_EXACT_REQ = re.compile(r"^\s*([A-Za-z0-9._-]+)\s*(?:\[[^\]]*\])?\s*==\s*([^\s;,]+)")
_REQ_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_VERSION = re.compile(r"^(\d+(?:\.\d+)*)(.*)$")


def _is_below(pin: str, required: str) -> bool:
    """True unless ``pin`` is provably ``required`` or later."""
    a, b = _VERSION.match(pin), _VERSION.match(required)
    if pin == required:
        return False
    if not a or not b:
        return True
    ra, rb = ([int(x) for x in m.group(1).split(".")] for m in (a, b))
    n = max(len(ra), len(rb))
    ra, rb = ra + [0] * (n - len(ra)), rb + [0] * (n - len(rb))
    if ra != rb:
        return ra < rb
    if a.group(2) == b.group(2):
        return False
    return not (a.group(2) == "" and re.match(r"(a|b|rc)\d", b.group(2)))


def exact_requirements(requires_dist: Any) -> list[tuple[str, str]]:
    """[(dist_key, version), ...] of the exact requirements outside extras."""
    found = [_EXACT_REQ.match(str(req)) for req in requires_dist or [] if "extra ==" not in str(req)]
    return [(_dist_key(m.group(1)), m.group(2)) for m in found if m]


def pins_below_required(pins: dict[str, str], requires_dist: Any) -> list[str] | None:
    """Pins older than the exact requirement of the target; None when unread."""
    if not isinstance(requires_dist, list):
        return None
    return sorted(f"{key}=={pins[key]} < {ver}" for key, ver in exact_requirements(requires_dist)
                  if key in pins and _is_below(pins[key], ver))


def unrequired_moves(
    old_pins: dict[str, str],
    changed: dict[str, str],
    requires: dict[str, Any],
    target: str,
) -> list[str]:
    """Changed pins no release accounts for, each named; ``requires`` holds the
    requires_dist of every changed pin, and an unread one names nothing.

    An added pin must be reached from a pin main already had: two added pins
    naming each other, or one naming itself in an extra, show nothing."""
    reached = [k for k in changed if k in old_pins]
    for key in reached:  # grows while it is read
        for req in requires[key] or []:
            m = _REQ_NAME.match(str(req))
            name = _dist_key(m.group(1)) if m else ""
            if name in changed and name not in reached:
                reached.append(name)
    out = [f"nothing that changed requires the added {k}=={v}" for k, v in changed.items() if k not in reached]
    wanted = [("homeassistant", target), *exact_requirements(requires.get("homeassistant"))]
    out += [
        f"{k}=={v} is below main's {old_pins[k]}; it moves down and the target does not require it"
        for k, v in changed.items()
        if k in old_pins and _is_below(v, old_pins[k]) and (k, v) not in wanted
    ]
    return out


def verify_bundle(
    old_lock: str,
    new_lock: str,
    expected_base_sha: str,
    budget: dict[str, Any],
    target: str,
    *,
    docker_ver: str = "",
    now: datetime | None = None,
    opener=None,
) -> tuple[int, dict[str, Any]]:
    """Independently verify candidate lock in `publish` (never trusting `prepare` metadata).

    Returns (rc, report):
      4 -> concurrent-main race (`sha256(old_lock) != expected_base_sha`) -> skip-base-moved
      1 -> invariant refusal, a yanked package, hashes PyPI does not list, or a pin
           added or moved down that nothing requires
      0 -> valid bundle (inspect `report['cooldown_ok']` and `report['new_sdist_only']`)
    """
    actual_base_sha = sha256_text(old_lock)
    if expected_base_sha and actual_base_sha != expected_base_sha.strip():
        return 4, {
            "status": "skip-base-moved",
            "expected_base_sha": expected_base_sha.strip(),
            "actual_base_sha": actual_base_sha,
            "target": target,
        }

    problems = lock_problems(old_lock, new_lock, budget, target)
    tr = _typing_ruler()
    old_pins = tr.lock_pins(old_lock)
    new_pins = tr.lock_pins(new_lock)
    changed = {
        k: new_pins[k]
        for k in sorted(new_pins)
        if old_pins.get(k) != new_pins[k]
    }
    if not changed:
        problems.append("no package versions changed between old and new lock")

    if problems:
        return 1, {
            "status": "invalid",
            "target": target,
            "problems": problems,
            "changed": changed,
            "cooldown_ok": False,
        }

    removed = sorted(set(old_pins) - set(new_pins))
    now_utc = parse_iso_utc(now) or datetime.now(timezone.utc)
    pkg_reports: dict[str, dict[str, Any]] = {}
    new_sdist_only: list[str] = []
    stanzas = lock_stanzas(new_lock)
    triple_origin = False
    requires: dict[str, Any] = {}

    for pkg, ver in changed.items():
        meta = fetch_pypi_release(pkg, ver, opener=opener)
        requires[pkg] = meta["requires_dist"]
        if meta["any_yanked"]:
            problems.append(f"yanked package on PyPI: {pkg}=={ver}")
        if set(_HASH.findall(stanzas[pkg][1])) != meta["sha256"]:
            problems.append(f"the hashes of {pkg}=={ver} are not the digests PyPI lists "
                            f"(HTTP {meta['http_status']})")
        if not meta["has_wheel"]:
            old_ver = old_pins.get(pkg)
            if old_ver is None:
                new_sdist_only.append(f"{pkg}=={ver}")
            else:
                old_meta = fetch_pypi_release(pkg, old_ver, opener=opener)
                if old_meta["http_status"] != 200 or old_meta["has_wheel"]:
                    new_sdist_only.append(f"{pkg}=={ver}")
        age_h: float | None = None
        if meta["newest_upload_iso"]:
            dt = parse_iso_utc(meta["newest_upload_iso"])
            if dt is not None:
                age_h = (now_utc - dt).total_seconds() / 3600.0
        pkg_reports[pkg] = {
            "version": ver,
            "old_version": old_pins.get(pkg),
            "http_status": meta["http_status"],
            "has_wheel": meta["has_wheel"],
            "newest_upload_iso": meta["newest_upload_iso"],
            "age_hours": round(age_h, 3) if age_h is not None else None,
        }

    problems.extend(unrequired_moves(old_pins, changed, requires, target))

    if "homeassistant" in pkg_reports:
        gh_ok = bool(docker_ver == target) and github_release_exists(target, opener=opener)
        triple_origin = bool(gh_ok and pkg_reports["homeassistant"]["has_wheel"])
    ha_req_h = TRIPLE_ORIGIN_HOURS if triple_origin else FALLBACK_HA_HOURS

    cooldown_ok = True
    for pkg, info in pkg_reports.items():
        req_h = ha_req_h if pkg == "homeassistant" else TRANSITIVE_HOURS
        info["required_hours"] = req_h
        age = info["age_hours"]
        ok = age is not None and age >= req_h
        info["cooldown_ok"] = ok
        if not ok:
            cooldown_ok = False

    report = {
        "status": "invalid" if problems else "ok",
        "target": target,
        "old_ha": old_pins.get("homeassistant", ""),
        "new_ha": new_pins.get("homeassistant", ""),
        "base_lock_sha256": actual_base_sha,
        "new_lock_sha256": sha256_text(new_lock),
        "changed": changed,
        "packages": pkg_reports,
        "triple_origin": triple_origin,
        "new_sdist_only": sorted(new_sdist_only),
        "removed_pins": removed,
        "below_required": pins_below_required(new_pins, requires.get("homeassistant")),
        "cooldown_ok": cooldown_ok,
        "problems": problems,
    }
    return (1 if problems else 0), report


def automerge_refusals(
    pr: dict[str, Any],
    files: list[dict[str, Any]],
    repo: str,
) -> list[str]:
    """Fast API-only clauses (1 & 2) shared by `bus.sh` P850 and `verify_automerge`."""
    why: list[str] = []
    if not isinstance(pr, dict):
        return ["pull request payload is not an object"]
    user = pr.get("user") or {}
    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):
        why.append(
            f"author is {user.get('login')!r} (id {user.get('id')}), not {AUTHOR} (id {AUTHOR_ID})"
        )
    head, base = pr.get("head") or {}, pr.get("base") or {}
    if (
        head.get("ref"),
        base.get("ref"),
        (head.get("repo") or {}).get("full_name"),
        (base.get("repo") or {}).get("full_name"),
    ) != (STANDING, "main", repo, repo):
        why.append(f"not {STANDING} -> main within {repo}")
    if pr.get("state") != "open":
        why.append(f"state is {pr.get('state')!r}, not 'open'")
    if pr.get("draft") is not False:
        why.append(f"draft is {pr.get('draft')!r}, must be False")
    if pr.get("mergeable") is False:
        why.append("conflicts with main")
    if [
        (f.get("filename"), f.get("status"), f.get("previous_filename"))
        for f in files
    ] != [(LOCK_REL, "modified", None)]:
        why.append(
            f"diff is not {LOCK_REL} alone modified in place: "
            f"{[(f.get('filename'), f.get('status')) for f in files]}"
        )
    return why


def verify_automerge(
    pr: dict[str, Any],
    files: list[dict[str, Any]],
    commits: list[dict[str, Any]],
    old_lock: str,
    new_lock: str,
    budget: dict[str, Any],
    codeowners_text: str,
    report: dict[str, Any],
    mypy_rc: int,
    automerge_var: str,
    repo: str,
    head: str,
    checked_lock: str,
) -> list[str]:
    """Evaluate all 9 fail-closed clauses for PR auto-merge; [] means pass.

    ``head`` is the commit ``new_lock`` was read from, ``checked_lock`` the lock
    mypy ran on."""
    why: list[str] = []

    # Clause 1 & 2: Identity, branch, state, exact write-set, commit head match
    why.extend(automerge_refusals(pr, files, repo))
    if not isinstance(pr, dict):
        return why
    head_sha = str((pr.get("head") or {}).get("sha") or "")
    if not commits:
        why.append("commit list is empty")
    elif not head_sha or any(str(c.get("sha") or "") != head_sha for c in commits):
        why.append("not every PR commit matches the verified head SHA")
    if head_sha != head:
        why.append(f"the pull request head {head_sha[:12]} is not the head whose lock was read")
    if new_lock != checked_lock:
        why.append("the lock at the head differs from the lock mypy checked")

    # Clause 3: Zero code-owned paths
    try:
        owned_paths = _dependabot_merge().owned(codeowners_text, [LOCK_REL])
    except Exception as exc:
        why.append(f"CODEOWNERS check failed: {exc}")
    else:
        if owned_paths:
            why.append(f"{LOCK_REL} is code-owned: {owned_paths}")

    # Clauses 4 & 5: main's header and lines, nothing but pins and hashes, the
    # budget's pair and the target's release; and all that verify-bundle refused
    why.extend(lock_problems(old_lock, new_lock, budget, str(report.get("target") or "")))
    if report.get("problems") != []:
        why.append(f"verify-bundle refused the lock: {report.get('problems')!r}")

    # Clause 6: Zero new sdist-only packages (independently computed in publish)
    new_sdist = report.get("new_sdist_only")
    if not isinstance(new_sdist, list) or new_sdist:
        why.append(f"new sdist-only package(s) require manual review: {new_sdist!r}")
    removed = report.get("removed_pins")
    if removed != []:
        why.append(f"pin(s) removed from the lock: {removed!r}")
    below = report.get("below_required")
    if below != []:
        why.append(f"pin(s) below the target's own requirement (None: unread): {below!r}")

    # Clause 7: Zero typing regressions
    if int(mypy_rc) != 0:
        why.append(f"mypy exited {mypy_rc} (must be 0)")

    # Clause 8: Tiered cooldown (independently computed in publish)
    if report.get("cooldown_ok") is not True:
        why.append("release-age cooldown not yet satisfied")

    # Clause 9: Rollout gate
    if automerge_var != "on":
        why.append(f"HA_TYPING_AUTOMERGE is {automerge_var!r}, not 'on'")

    return why


def standing_approvals(reviews: list[dict[str, Any]], head: str | None = None) -> list[int]:
    """Ids of the approver App's approvals still standing (at ``head``, if given:
    a dismissal takes them at any head, bus.sh's exemption only the head's own)."""
    return [
        r["id"] for r in reviews
        if r.get("state") == "APPROVED"
        and (r.get("user") or {}).get("login") == APPROVER
        and (head is None or r.get("commit_id") == head)
    ]


def gate_green(check_runs: list[dict[str, Any]], head: str) -> bool:
    """The newest GitHub Actions check run named ``gate`` at ``head`` succeeded."""
    runs = [
        r for r in check_runs
        if r.get("name") == GATE_CHECK
        and r.get("head_sha") == head
        and (r.get("app") or {}).get("slug") == "github-actions"
    ]
    if not runs:
        return False
    newest = max(runs, key=lambda r: r.get("id") or 0)
    return (newest.get("status"), newest.get("conclusion")) == ("completed", "success")


def _api(method: str, path: str, header: Path, body: dict[str, Any] | None = None, *, opener=None) -> tuple[int, Any]:
    """One REST call with the header file's `Authorization:` line."""
    name, _, value = header.read_text(encoding="utf-8").strip().partition(":")
    req = urllib.request.Request(
        f"{API}/{path}",
        data=None if body is None else json.dumps(body).encode("utf-8"),
        method=method,
        headers={name: value.strip(), "Accept": "application/vnd.github+json",
                 "User-Agent": "hpo-ha-typing-bump/1"},
    )
    try:
        with (opener or urllib.request.urlopen)(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return int(getattr(resp, "status", 200)), json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        return int(exc.code), None
    except (OSError, urllib.error.URLError, ValueError):
        return 0, None


class Unread(Exception):
    pass


def _read(call, path: str, header: Path) -> Any:
    code, got = call("GET", path, header)
    if code != 200 or got is None:
        raise Unread(f"HTTP {code} for {path}")
    return got


def _read_all(call, path: str, header: Path) -> list[dict[str, Any]]:
    """Every page: the newest review is on the last one."""
    out: list[dict[str, Any]] = []
    page = 1
    while True:
        got = _read(call, f"{path}?per_page=100&page={page}", header)
        out += got
        if len(got) < 100:
            return out
        page += 1


def withdraw(num: int, repo: str, author: Path, *, call=_api) -> None:
    """Dismiss every standing approval of the approver App on ``num``."""
    for rid in standing_approvals(_read_all(call, f"repos/{repo}/pulls/{num}/reviews", author)):
        code, _ = call(
            "PUT", f"repos/{repo}/pulls/{num}/reviews/{rid}/dismissals", author,
            {"message": "The approval stands only while ha-typing-bump.yml merges this head.",
             "event": "DISMISS"})
        if code != 200:
            raise Unread(f"HTTP {code} for the dismissal of review {rid} on #{num}")


def withdraw_open(repo: str, author: Path, *, call=_api) -> list[int]:
    """`withdraw` on every open pull request of the standing branch."""
    path = f"repos/{repo}/pulls?state=open&per_page=100&head={repo.partition('/')[0]}:{STANDING}"
    nums = [pr["number"] for pr in _read(call, path, author)]
    for num in nums:
        withdraw(num, repo, author, call=call)
    return nums


def land(
    num: int,
    head: str,
    repo: str,
    headers: dict[str, Path | None],
    refusals,
    *,
    call=_api,
) -> tuple[int, list[str]]:
    """Read every condition, then ``gate``, then approve and merge ``head``.

    Nothing is armed. ``refusals(pr, files, commits)`` is every condition, read in
    this run. The approver App's approval is given only with ``gate`` green at
    ``head``, right before a merge pinned to it, and is withdrawn on every other
    answer than a merge. ``headers`` holds the Authorization header files: author,
    checks and approver (None: stop before the approval). rc 0: merged, pending or
    refused; 3: ready, no approver given; 1: a write failed; 2: unread, or an
    approval not withdrawn."""
    pull, author = f"repos/{repo}/pulls/{num}", headers["author"]
    try:
        withdraw(num, repo, author, call=call)
        why = refusals(_read(call, pull, author), _read_all(call, f"{pull}/files", author),
                       _read_all(call, f"{pull}/commits", author))
        if why:
            lines = [f"REFUSED: {w}" for w in why]
            return 0, lines
        checks = _read(call, f"repos/{repo}/commits/{head}/check-runs?check_name={GATE_CHECK}&per_page=100",
                       headers["checks"])
        if not gate_green(checks.get("check_runs") or [], head):
            return 0, [f"pending: gate is not green at {head[:12]}; a later run merges"]
        if headers["approver"] is None:
            return 3, [f"ready: every condition holds and gate is green at {head[:12]}"]
        step = "approval"
        code, _ = call("POST", f"{pull}/reviews", headers["approver"], {
            "commit_id": head, "event": "APPROVE",
            "body": f"Automated HA typing-lock bump at {head}: every verify-automerge "
                    "clause passed (decision 0011)."})
        if code == 200:
            step = "merge"
            code, _ = call("PUT", f"{pull}/merge", author, {"sha": head, "merge_method": "merge"})
            if code == 200:
                return 0, [f"merged #{num} at {head[:12]}"]
        withdraw(num, repo, author, call=call)
    except Unread as exc:
        return 2, [f"unread: {exc}"]
    if step == "merge" and code in (405, 409):  # the ruleset is not met, or the head moved
        return 0, [f"::warning title=ha-typing-bump::gate is green at {head[:12]} and GitHub refused "
                   f"the merge of #{num} (HTTP {code}); approval withdrawn, a later run tries again"]
    return 1, [f"{step} refused at {head[:12]}: HTTP {code}"]


def branch_refusals(repo_dir: Path, base: str, head: str) -> list[str]:
    """Why ``head`` may not be overwritten: it is ahead of ``base`` by anything
    but one commit by the author App touching the lock alone."""
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo_dir), *args], check=True,
                              capture_output=True, text=True).stdout

    try:
        ahead = git("rev-list", f"{base}..{head}").split()
        if not ahead:
            return []
        if len(ahead) != 1:
            return [f"{len(ahead)} commits ahead of {base}, not one"]
        author, committer = git("log", "-1", "--format=%ae%n%ce", ahead[0]).splitlines()
        changed = git("diff-tree", "--no-commit-id", "--name-status", "-r", ahead[0]).splitlines()
    except (subprocess.CalledProcessError, ValueError) as exc:
        return [f"branch unread: {exc}"]
    why = []
    if author != AUTHOR_EMAIL:
        why.append(f"commit author is {author}, not the App")
    if committer != AUTHOR_EMAIL:
        why.append(f"committer is {committer}, not the App")
    if changed != [f"M\t{LOCK_REL}"]:
        why.append(f"the commit does not touch the lock alone: {changed}")
    return why


def decide_pr_action(
    open_pr: dict[str, Any] | None,
    open_pr_ha: str,
    target: str,
    mypy_rc: int,
) -> str:
    """Return open-ready | open-draft | update-ready | update-draft | land | already-open."""
    clean = int(mypy_rc) == 0
    if not open_pr:
        return "open-ready" if clean else "open-draft"

    is_draft = bool(open_pr.get("draft"))
    if open_pr_ha.strip() == target.strip() and open_pr.get("mergeable") is not False:
        if clean and not is_draft:
            return "land"  # every run reads the conditions again, switch on or off
        if not clean and is_draft:
            return "already-open"

    return "update-ready" if clean else "update-draft"


def print_title(target: str) -> str:
    return f"chore(typing): bump homeassistant to {target}"


def _old_enough_line(target: str, info: dict[str, Any]) -> str:
    """When the unattended merge may take the release; the pull request itself opens at once."""
    published = parse_iso_utc(info.get("newest_upload_iso"))
    hours = info.get("required_hours")
    if published is None or hours is None:
        return (f"The unattended merge does not take `homeassistant` `{target}`: its PyPI publish "
                "time could not be read.")
    # Up to the next whole minute, so the text is never earlier than the check.
    at = (published + timedelta(hours=hours, seconds=59, microseconds=999999)).replace(second=0, microsecond=0)
    return (f"`homeassistant` `{target}` is {hours:g} h old at {at:%Y-%m-%d %H:%M} UTC. The "
            "unattended merge waits at least until then; a review before then is of a younger release.")


def print_body(
    report: dict[str, Any],
    head_sha: str,
    base_sha: str,
    *,
    mypy_rc: int = 0,
    run_url: str = "",
) -> str:
    """Generate a `policy_lint.mjs --pr-body`-compliant PR body.

    mypy ran beside the new releases' own code, so its output is linked, not quoted."""
    old_ha = report.get("old_ha") or "unknown"
    target = report.get("target") or report.get("new_ha") or "unknown"
    changed = report.get("changed") or {}
    changed_summary = ", ".join(f"`{k}=={v}`" for k, v in sorted(changed.items()))
    is_draft = int(mypy_rc) != 0

    lines = [
        "_Requested by **tvofi**_",
        "",
        f"Automated Home Assistant stable typing-lock bump (`.github/workflows/ha-typing-bump.yml`, "
        f"decision `0011`): updates `{LOCK_REL}` from `homeassistant` `{old_ha}` to `{target}` "
        f"(changed: {changed_summary or 'none'})."
        + (
            " Opened as **Draft** because `mypy --strict` reported errors under the new release; "
            "it is not merged automatically; a seat or owner fixes the annotations on this branch."
            if is_draft
            else " All static lock invariants and `mypy --strict` passed on Linux `x86_64`."
        ),
        "",
        _old_enough_line(target, (report.get("packages") or {}).get("homeassistant") or {}),
        "",
        "Closing this pull request does not stop the bump: the next scheduled run opens a new one. "
        "The repository variable `HA_TYPING_AUTOMERGE` at anything but `on` stops the unattended "
        "merge; disabling the workflow stops the pull requests.",
        "",
        "## Head",
        "",
        f"`{head_sha}` (compiled on `origin/main` `{str(base_sha)[:12]}`; lock base SHA-256 "
        f"`{str(report.get('base_lock_sha256') or '')[:12]}`)",
        "",
        "## Mutation proof",
        "",
        f"Keeping `{LOCK_REL}` at `homeassistant` `{old_ha}` fails "
        f"`python3 tests/typing_ruler.py --stable-ha {target}` (exit 1); bumping the lock to "
        f"`{target}` passes `--stable-ha {target}` (exit 0) and is verified by `tests / typing`.",
        "",
        "## Null control",
        "",
        f"n/a: lockfile-only dependency bump in `{LOCK_REL}`; zero production files under "
        "`custom_components/` or budget files under `tests/*_budgets.json` changed.",
        "",
        "## Figures",
        "",
        "- typing lock & source invariants: `python3 tests/typing_ruler.py`",
        "- pinned Linux `mypy --strict` census: `.venv-typing/bin/python tests/typing_ruler.py --mypy`",
        "",
        "## Red checks",
        "",
        "`nightly-status` may stand red on `main` when `nightly-ha (stable)` exceeds its 72h "
        "typing-pin grace window for this release; this pull request is the automated bump that "
        "clears it. No cheaper detector exists than `nightly-ha (stable)`'s own `--stable-ha` "
        "check; its standing cost is one scheduled `ha-typing-bump` run.",
        "",
        "## Forward-carry",
        "",
        "none",
        "",
        "## Friction",
        "",
        "none",
        "",
        "## Contribution licence",
        "",
        "- [x] Written by this repository's own typing-lock automation under the three points of "
        "the contributing guide's licence section.",
        "Third-party: none",
    ]
    if is_draft:
        lines.extend(["", "## Mypy breakage diagnostics", "",
                      f"The log of the `check` job of {run_url} lists the errors."])
    body = "\n".join(lines) + "\n"
    if _CLOSING_KEYWORD.search(body):
        raise ValueError("generated PR body contains a GitHub issue-closing keyword")
    return body


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cr = sub.add_parser("check-release")
    p_cr.add_argument("--lock", required=True)
    p_cr.add_argument("--target", required=True)

    p_co = sub.add_parser("compile")
    p_co.add_argument("--lock", required=True)
    p_co.add_argument("--budget", required=True)
    p_co.add_argument("--target", required=True)
    p_co.add_argument("--uv", required=True)
    p_co.add_argument("--out", required=True)
    p_co.add_argument("--base-sha-out", default="")
    p_co.add_argument("--python-version", default="")

    p_vb = sub.add_parser("verify-bundle")
    p_vb.add_argument("--old-lock", required=True)
    p_vb.add_argument("--new-lock", required=True)
    p_vb.add_argument("--expected-base-sha", required=True)
    p_vb.add_argument("--budget", required=True)
    p_vb.add_argument("--target", required=True)
    p_vb.add_argument("--docker-ver", default="")
    p_vb.add_argument("--report-out", required=True)

    p_wd = sub.add_parser("withdraw")
    p_wd.add_argument("--repo", required=True)
    p_wd.add_argument("--author-header", required=True)

    p_ld = sub.add_parser("land")
    for flag in ("--old-lock", "--new-lock", "--checked-lock", "--budget", "--codeowners",
                 "--report", "--automerge-var", "--repo", "--head", "--author-header", "--checks-header"):
        p_ld.add_argument(flag, required=True)
    p_ld.add_argument("--pr", type=int, required=True)
    p_ld.add_argument("--mypy-rc", type=int, required=True)
    p_ld.add_argument("--approver-header", default="")

    p_br = sub.add_parser("verify-branch")
    for flag in ("--repo-dir", "--base", "--head"):
        p_br.add_argument(flag, required=True)

    p_ar = sub.add_parser("automerge-refusals")
    p_ar.add_argument("--pr-json", required=True)
    p_ar.add_argument("--files-json", required=True)
    p_ar.add_argument("--reviews-json", required=True)
    p_ar.add_argument("--head", required=True)
    p_ar.add_argument("--repo", required=True)

    p_da = sub.add_parser("decide-pr-action")
    p_da.add_argument("--open-pr-json", required=True)
    p_da.add_argument("--open-pr-ha", default="")
    p_da.add_argument("--target", required=True)
    p_da.add_argument("--mypy-rc", type=int, required=True)

    p_pt = sub.add_parser("print-title")
    p_pt.add_argument("--target", required=True)

    for bname in ("print-body", "render-pr-body"):
        p_pb = sub.add_parser(bname)
        p_pb.add_argument("--report", required=True)
        p_pb.add_argument("--head", required=True)
        p_pb.add_argument("--base", required=True)
        p_pb.add_argument("--mypy-rc", type=int, default=0)
        p_pb.add_argument("--run-url", default="")

    args = ap.parse_args(argv)

    if args.cmd == "check-release":
        st, detail = check_release(read_exact(args.lock), args.target)
        print(f"status={st}")
        print(f"detail={detail}")
        return 0

    if args.cmd == "compile":
        try:
            compile_lock(
                Path(args.lock),
                Path(args.budget),
                args.target,
                args.uv,
                Path(args.out),
                Path(args.base_sha_out) if args.base_sha_out else None,
                python_version=args.python_version or None,
            )
        except Exception as exc:
            print(f"compile failed: {exc}", file=sys.stderr)
            return 1
        print(f"compiled {args.out} for homeassistant=={args.target}")
        return 0

    if args.cmd == "verify-bundle":
        rc, report = verify_bundle(
            read_exact(args.old_lock),
            read_exact(args.new_lock),
            args.expected_base_sha,
            json.loads(Path(args.budget).read_text(encoding="utf-8")),
            args.target,
            docker_ver=args.docker_ver,
        )
        Path(args.report_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(
            f"status={report['status']} cooldown_ok={report.get('cooldown_ok')} "
            f"new_sdist={len(report.get('new_sdist_only') or [])}"
        )
        return rc

    if args.cmd == "withdraw":
        try:
            nums = withdraw_open(args.repo, Path(args.author_header))
        except Unread as exc:
            print(f"unread: {exc}")
            return 2
        print(f"no approval of {APPROVER} stands on {nums or 'any open pull request'}")
        return 0

    if args.cmd == "land":
        def refusals(pr, files, commits):
            return verify_automerge(
                pr,
                files,
                commits,
                read_exact(args.old_lock),
                read_exact(args.new_lock),
                json.loads(Path(args.budget).read_text(encoding="utf-8")),
                Path(args.codeowners).read_text(encoding="utf-8"),
                json.loads(Path(args.report).read_text(encoding="utf-8")),
                args.mypy_rc,
                args.automerge_var,
                args.repo,
                args.head,
                read_exact(args.checked_lock),
            )

        headers = {
            "author": Path(args.author_header),
            "approver": Path(args.approver_header) if args.approver_header else None,
            "checks": Path(args.checks_header),
        }
        rc, lines = land(args.pr, args.head, args.repo, headers, refusals)
        print("\n".join(lines))
        return rc

    if args.cmd == "verify-branch":
        why = branch_refusals(Path(args.repo_dir), args.base, args.head)
        for line in why:
            print(f"REFUSED: {line}")
        return 1 if why else 0

    if args.cmd == "automerge-refusals":
        try:
            pr = json.loads(Path(args.pr_json).read_text(encoding="utf-8"))
            files = json.loads(Path(args.files_json).read_text(encoding="utf-8"))
            if not isinstance(files, list) or not all(isinstance(f, dict) for f in files):
                raise ValueError("files payload must be a list of objects")
            reviews = json.loads(Path(args.reviews_json).read_text(encoding="utf-8"))
            if not isinstance(reviews, list) or not all(isinstance(r, dict) for r in reviews):
                raise ValueError("reviews payload must be a list of objects")
        except Exception as exc:
            print(f"REFUSED: unreadable payload: {exc}")
            return 1
        why = automerge_refusals(pr, files, args.repo)
        if not standing_approvals(reviews, args.head):
            why.append(f"no standing approval of {APPROVER} at the head")
        if why:
            for line in why:
                print(f"REFUSED: {line}")
            return 1
        print("OK")
        return 0

    if args.cmd == "decide-pr-action":
        raw = Path(args.open_pr_json).read_text(encoding="utf-8").strip()
        open_pr = json.loads(raw) if raw and raw != "null" else None
        if isinstance(open_pr, list):
            open_pr = open_pr[0] if open_pr else None
        action = decide_pr_action(
            open_pr,
            args.open_pr_ha,
            args.target,
            args.mypy_rc,
        )
        print(action)
        return 0

    if args.cmd == "print-title":
        print(print_title(args.target))
        return 0

    if args.cmd in ("print-body", "render-pr-body"):
        report = json.loads(Path(args.report).read_text(encoding="utf-8"))
        sys.stdout.write(
            print_body(
                report,
                args.head,
                args.base,
                mypy_rc=args.mypy_rc,
                run_url=args.run_url,
            )
        )
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
