#!/usr/bin/env python3
"""The typing ruler (#303): three numbers, pinned, and none of them may grow.

    python3 tests/typing_ruler.py            # source-only; the gate runs this
    .venv-typing/bin/python tests/typing_ruler.py --mypy   # the `typing` job
    python3 tests/typing_ruler.py --print-requirements     # the pins, as pip lines
    python3 tests/typing_ruler.py --stable-ha VERSION      # nightly-ha's stable arm

#303 is not fixed by reducing its error count. It is fixed by making that
count a number nobody can game, after which reduction is ordinary work. So
this file lands before any annotation does, and it ratchets THREE numbers:

  errors        total mypy --strict errors under the pinned, stub-free ruler
  by_code       the same errors split by error code, ratcheted PER CODE
  type_ignores  in-line suppression occurrences, a separate hard metric at 0

The third is not a flag on the first. ``--warn-unused-ignores`` is in the
command and does NOT prevent ignore-stuffing: the judge measured annotating
four ``button.py`` ``__init__`` signatures properly at 427 -> 423, and adding
four ``# type: ignore[no-untyped-def]`` comments instead at 427 -> 423 --
identical, with the flag on throughout. It cannot fire, because a live ignore
is a *used* ignore and that flag only catches stale ones. Keep it for
staleness; count the ignores separately.

WHY by_code IS RATCHETED PER CODE. Partial annotation relabels rather than
reduces: typing the same members as ``object`` instead of ``Any`` moved the
count -3 where ``Any`` moved it -33, because ``object`` generates its own
downstream errors. A total that holds still while the mix churns is a change
that did nothing. A code absent from the recorded table has a budget of zero,
so relabelling into a fresh code fails rather than passing unseen.

THE SPLIT, AND WHY IT IS A SPLIT. ``type_ignores`` is a source scan needing no
toolchain, so it runs in the ordinary gate on every pull request. ``errors``
and ``by_code`` need the pinned toolchain, which no gate lane has, so they run
in the `typing` CI job -- the shape ``card_browser.mjs`` and ``nightly_ha.py``
already have. Making the one metric that needs nothing depend on a job that
installs a toolchain over the network would be the wrong way round: the guard
against ignore-stuffing would go unchecked exactly when the toolchain fails.

FOUR GUARDS, because a count is only worth what its guards are worth. Each
names the lever it exists to stop:

1. **The construction guard.** Total ``error:`` lines must EQUAL the lines
   under ``custom_components/heatpump_optimizer/``. That is what makes the
   number production-only *by construction* rather than by subtraction, and
   it is also how stub leakage is caught: with ``tests/hastub`` on the path
   there are error lines located inside it (55, measured), so the two numbers
   part company and this refuses. ``run.sh`` exports
   ``PYTHONPATH=$PWD/tests/hastub``, so that is not a hypothetical.
2. **The pin guard.** The installed mypy must equal the recorded pin, the
   installed homeassistant (whose own ``py.typed`` annotations mypy reads) the
   hashed lock's pin, and the interpreter must meet ``python_min``. A number
   from an unpinned tool is not the census. The pin is that PAIR and nothing
   more: the integration's own requirements carry no version in the budget
   because homeassistant constrains the same packages, so pinning them beside
   it does not tighten anything -- it can make the install unsatisfiable.
   Their resolution is recorded in the census rather than asserted. The
   homeassistant version lives in the lock alone, so a routine bump of it
   never touches the budget file.
3. **The exit-status guard.** mypy must exit 0 or 1. A toolchain that dies
   emits a line or two and a naive counter reads that as a near-perfect score;
   guard 1 catches it too, from the other side, since the dying line's path is
   inside an installed package rather than the integration.
4. **The suppression-surface guard.** Nothing in the tree may suppress a
   diagnostic. Stated as that property because an enumeration WAS the defect:
   this guard shipped inspecting four repo-root config file *names*, and mypy's
   inline per-module configuration comment is neither a config file nor a
   ``# type: ignore``, so it passed. Under the pinned toolchain three
   unannotated defs go 3 errors -> 0 with one such comment prepended, and all
   three ratcheted numbers then move the APPROVING way -- ``errors`` falls,
   ``by_code`` falls, ``type_ignores`` holds at 0 -- so ``ratchet()`` prints
   IMPROVED and not yet recorded and invites the next tranche to write the
   suppressed figure down. That is worse than missing a suppression: it rewards
   one. The split between this guard and ``type_ignores`` is by shape, not by
   kind: a suppression written INSIDE a source line is countable, so it is
   counted into that metric and ratcheted; a suppression that IS a file is not
   countable, so it is refused here.

WHAT THE GUARD DELIBERATELY DOES NOT COVER, said out loud so that silence is
not read as coverage:

* A mypy configuration outside the tree -- ``~/.mypy.ini``,
  ``$XDG_CONFIG_HOME/mypy/config``. No scan of the tree can see one; it cannot
  travel in a pull request; and CI is authoritative for ``errors`` and
  ``by_code``, so it can only mislead a local ``--mypy``. Closing it means
  ``--config-file=`` on the pinned invocation, which does work (measured), but
  that changes the command that produced the recorded census -- and the census
  cannot be re-derived below Python 3.14.2 (#504). Recorded as an exclusion
  rather than taken as an unverified flag.
* A settings flag added to ``run_mypy`` itself. A guard cannot defend the file
  it lives in; review does that.
* ``Any``, ``object`` and ``cast``. They change what the code claims rather
  than hiding what mypy said, and ``by_code`` already prices them -- see the
  relabelling paragraph above.
* Deleting or excluding a module. That changes what ships, guard 1 and the
  ``by_module`` table both show it, and it is not a suppression.

WHAT THIS DOES NOT DO. It does not annotate anything, and it does not close
#303. It also cannot run on a box below Python 3.14.2: the pinned
homeassistant will not install there (its Requires-Python), so ``--mypy`` refuses instead of quietly measuring
something else. See #504 -- the ruler is authoritative in CI, and a local
``--mypy`` is available only where the pins install.
"""
from __future__ import annotations

import argparse
import configparser
import contextlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_REL = "custom_components/heatpump_optimizer"
PACKAGE_DIR = REPO_ROOT / PACKAGE_REL
BUDGET_FILE = REPO_ROOT / "tests" / "typing_budgets.json"

# Every suppression that fits inside a source line. Counted per OCCURRENCE, not
# per line: `grep -c` counts lines, and two on one line are two.
#
# `# mypy:` is matched WHOLE rather than by naming the settings that suppress,
# because naming them is the mistake guard 4 was landed with. Measured under the
# pinned mypy with the ruler's own flags, three unannotated defs go 3 errors -> 0
# under each of `disable-error-code="..."`, `disable_error_code = ...`,
# `allow-untyped-defs` and `ignore-errors`, and mypy honours the comment at
# column 0 anywhere in the file rather than only above the code. This does not
# model that column rule -- mypy ignores an indented one, measured, so refusing
# it costs a false positive of exactly the shape a reader would misread anyway.
#
# `no_type_check` is here for the same reason and is not a comment: the
# decorator makes mypy skip the function's body and signature outright
# (measured, 3 -> 0), with no config file and no comment to find.
SUPPRESSION_RE = re.compile(
    r"#\s*type:\s*ignore"
    r"|#\s*mypy:"
    r"|\bno_type_check\b"
)

# `path:line: error: message  [code]`, with an optional column. `--no-error-summary`
# removes the trailing total; `note:` lines are not errors and are not counted.
ERROR_RE = re.compile(
    r"^(?P<path>[^:]+):(?P<line>\d+):(?:\d+:)?\s*error:\s*(?P<msg>.*?)"
    r"(?:\s*\[(?P<code>[A-Za-z0-9_-]+)\])?$"
)

# Basenames mypy reads configuration from. WHICH copy it reads depends on the
# invocation's working directory, which is not a property of the tree, so guard
# 4 looks for them everywhere rather than at the repository root only.
CONFIG_BASENAMES = ("mypy.ini", ".mypy.ini", "setup.cfg", "pyproject.toml")

# Not this repository's source: `.git` alone is most of the walk, and an
# installed dependency's own mypy section is not a configuration OF this tree.
# A virtual environment is pruned by its `pyvenv.cfg` rather than by name --
# tests.yml builds `.venv-typing` at the repository root and .gitignore does not
# cover that name, so a source-lane run beside one found `[tool.mypy]` inside
# site-packages and refused, naming a third-party package.
UNWALKED_DIRS = (".git", "__pycache__", "node_modules", "site-packages")
VENV_MARKER = "pyvenv.cfg"


class Report:
    def __init__(self, title: str) -> None:
        self.title = title
        self.failures = 0
        self.checks = 0
        print(f"\n=== {title} ===")

    def check(self, name: str, ok: object, detail: str = "") -> bool:
        self.checks += 1
        if ok:
            print(f"  ok   {name}")
        else:
            self.failures += 1
            print(f"  FAIL {name}" + (f"  [{detail}]" if detail else ""))
        return bool(ok)

    def note(self, name: str, detail: str = "") -> None:
        print(f"  ..   {name}" + (f"  [{detail}]" if detail else ""))

    def close(self, label: str) -> int:
        if self.failures:
            print(f"\n{self.failures} of {self.checks} {label} FAILED")
            return 1
        print(f"\nALL {self.checks} {label} PASSED")
        return 0


# A VERBATIM copy of tests/structure.py's cap_problem, the recorded-number
# barrier every ratchet shares (#1583's review). This grader is a single
# standard-library file on purpose -- a job may restore it from the base
# and run it under `python3 -I`, where a sibling import neither resolves
# nor stays the base's -- so it carries the copy, and tests/entities.py
# refuses any copy that differs from the original by one character.
def cap_problem(where: str, table: object, key: str, *, integer: bool = False,
                low: float = 0.0, low_open: bool = False,
                high: float | None = None) -> str | None:
    """Why ``table[key]`` cannot be a ratchet's recorded number, or None.

    The class this closes (#1583's review): Python's json reads ``NaN``,
    ``Infinity``, ``-Infinity`` and ``1e999`` as floats without complaint, and
    every comparison against NaN is False. Neither ``current > nan`` nor
    ``raw < nan`` ever fires, so a cap edited to NaN was an unlimited raise
    that this script printed as ``ok cut_views 110 <= nan``. Infinity passes
    by arithmetic. The other spellings fail differently per script and none of
    them says why: a string crashed one comparison and ``float()``-coerced in
    another (``"nan"`` into NaN), and a bool is 0 or 1 to Python.

    So every ratchet calls this on load and refuses before it compares. It
    refuses: an absent key, a bool, anything not an int or float, a
    non-finite number, a float where ``integer`` asks for a count, a value
    below ``low`` (or equal to it when ``low_open``), and one above ``high``.
    The message names the file, the key and the value, so the refusal is the
    fix's instructions.
    """
    if not isinstance(table, dict) or key not in table:
        return (f"{where}: {key} is absent -- a ratchet with no recorded "
                f"number compares against nothing")
    value = table[key]
    label = f"{where}: {key}={value!r:.40}"
    if isinstance(value, bool):
        return (f"{label} is a boolean, which Python compares as "
                f"{int(value)}; record the number")
    if not isinstance(value, (int, float)):
        return f"{label} is a {type(value).__name__}, not a number"
    # An int before isfinite: json reads a 400-digit integer as an exact int,
    # and math.isfinite (like every float() a ratchet then applies) raises
    # OverflowError on one no float can hold.
    if isinstance(value, int):
        if abs(value) > 2 ** 53:
            return (f"{label} is past the largest integer a float holds "
                    f"exactly, so no comparison with a measurement means "
                    f"anything")
    elif not math.isfinite(value):
        return (f"{label} is not finite: every comparison against NaN is "
                f"false and nothing exceeds Infinity, so this cap would be an "
                f"unlimited raise")
    if integer and not isinstance(value, int):
        return f"{label} is a float where a count is recorded"
    if value < low or (low_open and value == low):
        return f"{label} is {'at or ' if low_open else ''}below {low:g}"
    if high is not None and value > high:
        return f"{label} is above {high:g}"
    return None


def budgets() -> dict:
    return json.loads(BUDGET_FILE.read_text())


def budget_problems(budget: dict) -> list[str]:
    """Every recorded count here that cannot serve as a cap.

    Through `cap_problem` (the verbatim copy above), the barrier every
    ratchet shares: `ignores > nan` is False, so a NaN `type_ignores` or census row was an unlimited
    raise this ruler printed as "did not grow" (#1583's review). Every number
    is a non-negative integer count. `census` may be null -- the documented
    not-yet-recorded state the `typing` job refuses -- but a recorded one has
    an `errors` count and a `by_code` table of counts.
    """
    where = BUDGET_FILE.name
    out = [cap_problem(where, budget, "type_ignores", integer=True)]
    census = budget.get("census")
    if census is not None:
        out.append(cap_problem(where, census, "errors", integer=True))
        by_code = census.get("by_code") if isinstance(census, dict) else None
        if not isinstance(by_code, dict):
            out.append(f"{where}: census.by_code={by_code!r} is not a table of counts")
        else:
            out.extend(cap_problem(where, by_code, code, integer=True)
                       for code in sorted(by_code))
    return [p for p in out if p]


#: Set by the selftest's lane drive so it runs once (see ``selftest``).
_BARRIER_DRIVEN = False


def budget_refused(report: Report, budget: dict) -> bool:
    """Refuse, as a failed check, a budget ``budget_problems`` rejects."""
    problems = budget_problems(budget)
    report.check(
        "every recorded typing count is a finite non-negative integer",
        not problems,
        "; ".join(problems) + ". Restore the recorded value; no comparison "
        "below can use it",
    )
    return bool(problems)


def head_sha() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True
    )
    return out.stdout.strip() or "unknown"


# ---------------------------------------------------------------------------
# source-only measurements: no toolchain, so the ordinary gate runs them


def count_suppressions() -> tuple[int, list[str]]:
    """In-line suppression occurrences in the integration, with evidence.

    The rule, stated because a number without its rule is not re-derivable
    (`fixer.md` step 8): every match of SUPPRESSION_RE in every ``*.py`` under
    ``custom_components/heatpump_optimizer``, counted per match rather than per
    line, with no exclusions -- a match inside a string or a docstring counts,
    because a rule with an exception is a rule with a hiding place.

    The metric keeps the name ``type_ignores`` in the budget file: the recorded
    value is 0 and every form counted here is 0, so widening what it counts
    moves no number.
    """
    total = 0
    where: list[str] = []
    for path in sorted(PACKAGE_DIR.rglob("*.py")):
        rel = path.relative_to(REPO_ROOT)
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            for _ in SUPPRESSION_RE.finditer(line):
                total += 1
                where.append(f"{rel}:{lineno}: {line.strip()}")
    return total, where


def _carries_mypy_settings(path: Path) -> bool:
    """Whether a candidate config file actually configures mypy.

    Parsed, not substring-matched. ``[tool."mypy"]`` is the same TOML key as
    ``[tool.mypy]`` and mypy honours it -- measured, 3 errors -> 0 -- while the
    substring test this replaces returned no finding for it. A file that will
    not parse falls back to the substring test rather than to silence.
    """
    if path.name in ("mypy.ini", ".mypy.ini"):
        return True
    text = path.read_text(errors="replace")
    if path.name == "pyproject.toml":
        try:
            return "mypy" in tomllib.loads(text).get("tool", {})
        except (tomllib.TOMLDecodeError, AttributeError):
            return "[tool.mypy" in text
    parser = configparser.ConfigParser()
    try:
        parser.read_string(text)
    except configparser.Error:
        return "[mypy" in text
    return any(s == "mypy" or s.startswith("mypy-") for s in parser.sections())


def find_suppression_surfaces() -> list[str]:
    """Whole-file suppression surfaces, as repository-relative paths.

    Two kinds, both file-shaped, which is why they are a guard rather than a
    ratcheted count:

    * a file mypy would take settings from, found anywhere in the tree.
      Root-only would encode today's command line instead of the prohibition;
      from the repository root mypy does not in fact read a nested one
      (measured), so a nested hit is a latent surface rather than a live one,
      and the guard's contract is that none exists. ``setup.cfg`` and
      ``pyproject.toml`` count only where they carry a mypy section -- they have
      other jobs, and this must not become a reason nobody may add one. An
      installed dependency is not this tree, so a virtual environment is pruned
      whole.
    * a ``.pyi`` beside a package source. mypy checks the stub INSTEAD of the
      module, so every error in that module disappears (measured, 3 -> 0) with
      no comment and no configuration anywhere to find.
    """
    found: list[str] = []
    for parent, dirs, names in os.walk(REPO_ROOT):
        if VENV_MARKER in names:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in UNWALKED_DIRS]
        for name in names:
            path = Path(parent, name)
            if name in CONFIG_BASENAMES and _carries_mypy_settings(path):
                found.append(str(path.relative_to(REPO_ROOT)))
    found += [str(p.relative_to(REPO_ROOT)) for p in PACKAGE_DIR.rglob("*.pyi")]
    return sorted(found)


# ---------------------------------------------------------------------------
# the pinned ruler itself


def installed_version(dist: str) -> str | None:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version(dist)
    except PackageNotFoundError:
        return None


def shadowing_stubs(dists: dict[str, bool]) -> list[str]:
    """The ``X-stubs`` distributions installed beside an X that carries its own types. mypy reads the stub first, so
    the census would grade another package's signatures: homeassistant-stubs 2026.9.3 beside homeassistant 2026.12.4
    read 29 errors on a clean tree (#5085). ``dists`` is each installed name, and whether it ships ``py.typed``."""
    return sorted(d for d in dists if d.endswith("-stubs") and dists.get(d.removesuffix("-stubs")))


def typed_distributions() -> dict[str, bool]:
    from importlib.metadata import distributions

    return {re.sub(r"[-_.]+", "-", d.name).lower(): any(f.name == "py.typed" for f in d.files or ()) for d in distributions() if d.name}


def requirement_lines(budget: dict) -> list[str]:
    """The pins, as pip lines. The third-party names carry NO version.

    They are present so ``import-not-found`` is zero, and homeassistant pins
    its own dependency ranges over the same packages, so pinning them beside it
    is not a tightening but a possibly unsatisfiable resolution. The lock
    decides; ``environment`` below records what it decided. ``homeassistant``
    is one of those names: its version is the lock's alone, and guard 2 holds
    the installed one to it.
    """
    ruler = budget["ruler"]
    return [
        f"mypy=={ruler['mypy']}",
        *sorted(ruler["third_party"]),
    ]


# The typing job installs this hashed lock, not --print-requirements (#1548).
LOCK = REPO_ROOT / "tests" / "requirements-typing.txt"


def _dist_key(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.lower())


def lock_pins(text: str) -> dict[str, str]:
    """The lock's exact pins, by normalised distribution name."""
    return {
        _dist_key(m.group(1)): m.group(2)
        for m in re.finditer(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==(\S+)", text, re.M)
    }


def lock_disagreements(budget: dict, text: str) -> list[str]:
    """Where the typing job's lock stops installing what ``requirement_lines`` names.

    The pair can move in the budget and not in the lock. Guard 2 would refuse
    that in CI, after the pull request; this is the same comparison made from
    the file, in the source lane, where it costs nothing.
    """
    key, pinned = _dist_key, lock_pins(text)
    out = []
    for line in requirement_lines(budget):
        name, _, version = line.partition("==")
        if key(name) not in pinned:
            out.append(f"{name} is not in the lock")
        elif version and pinned[key(name)] != version:
            out.append(f"{name}=={pinned[key(name)]} in the lock, =={version} in the budget")
    return out


def _release_triple(version: str) -> tuple[int, int, int] | None:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def _parse_iso_utc(value: str | datetime | None) -> datetime | None:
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


def _pypi_oldest_newer_published_at(pin: tuple[int, int, int], *, opener=None) -> datetime | None:
    """Publish time of the oldest plain homeassistant release past ``pin``: how
    long the lock has been behind. A later release does not move it."""
    url = "https://pypi.org/pypi/homeassistant/json"
    fetch = opener or urllib.request.urlopen
    try:
        with fetch(url, timeout=10) as resp:
            releases = json.loads(resp.read().decode("utf-8")).get("releases") or {}
        newer = [files for v, files in releases.items() if (_release_triple(v) or pin) > pin]
        times = [
            dt for files in newer for item in files
            if not item.get("yanked")
            and (dt := _parse_iso_utc(item.get("upload_time_iso_8601"))) is not None
        ]
    except (OSError, urllib.error.URLError, ValueError, TypeError, AttributeError):
        return None
    return min(times) if times else None


def stable_pin_status(
    lock_text: str,
    stable: str,
    *,
    grace_hours: float = 0.0,
    published_at: str | datetime | None = None,
    image_created: str | datetime | None = None,
    now: datetime | None = None,
    opener=None,
) -> tuple[str, str]:
    """('ok' | 'grace' | 'behind' | 'unread', why) for the lock's homeassistant pin
    against ``stable``, the release the nightly-ha stable arm's image resolves
    to (tvofi, 2026-12-06; 72h grace decoupling post-v12).

    'behind' refuses; a lock with no readable pin is refused too. 'unread' is
    an unresolved stable tag, or a behind pin whose age nothing gave: a warning,
    never a refusal. When ``grace_hours > 0`` and ``have < latest``, the age is
    that of the oldest release past the pin (PyPI, with ``image_created`` as
    fallback when PyPI is unreadable). An age ``<= grace_hours`` returns 'grace'
    (notice, exit 0), older returns 'behind' (failsafe, exit 1)."""
    pin = lock_pins(lock_text).get("homeassistant", "")
    have, latest = _release_triple(pin), _release_triple(stable)
    if have is None:
        return "behind", f"the lock pins no readable homeassistant release ({pin!r})"
    if latest is None:
        return "unread", f"the stable image's release is unresolved ({stable!r}); pin {pin} not compared"
    if have < latest:
        if grace_hours > 0:
            ts = _parse_iso_utc(published_at)
            source = "pypi"
            if ts is None:
                ts = _pypi_oldest_newer_published_at(have, opener=opener)
            if ts is None:
                ts = _parse_iso_utc(image_created)
                source = "image"
            if ts is None:
                return "unread", (
                    f"the typing lock pins homeassistant {pin}, behind stable {stable}, "
                    f"but neither PyPI nor image metadata gave a publish time; "
                    f"not refused"
                )
            now_utc = _parse_iso_utc(now) or datetime.now(timezone.utc)
            age_h = (now_utc - ts).total_seconds() / 3600.0
            if age_h <= grace_hours:
                return "grace", (
                    f"the typing lock pins homeassistant {pin}, behind stable {stable} "
                    f"({age_h:.1f}h behind via {source} <= {grace_hours:g}h grace window; "
                    f"awaiting ha-typing-bump)"
                )
            return "behind", (
                f"the typing lock pins homeassistant {pin}, behind stable {stable} for "
                f"{age_h:.1f}h via {source} (> {grace_hours:g}h grace window): bump it in "
                f"{LOCK.relative_to(REPO_ROOT)}"
            )
        return "behind", (f"the typing lock pins homeassistant {pin}, behind the latest "
                          f"stable {stable}: bump it in {LOCK.relative_to(REPO_ROOT)}")
    return "ok", f"the typing lock pins homeassistant {pin}; the stable image runs {stable}"


def third_party_versions(budget: dict, version_of=None) -> dict[str, str]:
    version_of = version_of or installed_version
    return {
        name: version_of(name) or "MISSING"
        for name in sorted(budget["ruler"]["third_party"])
    }


def check_pins(report: Report, budget: dict, *, lock_text: str | None = None,
               version_of=None, dists: dict[str, bool] | None = None) -> bool:
    """Guard 2. The interpreter and the two load-bearing pins.

    The pin is a PAIR -- mypy and homeassistant -- and only that pair is
    asserted: mypy against the budget, homeassistant against the lock. The
    third-party resolution is reported rather than asserted, because the lock
    owns it. No stub package may shadow a typed one. ``lock_text``,
    ``version_of`` and ``dists`` default to the committed lock and the running
    environment.
    """
    ruler = budget["ruler"]
    lock_text = LOCK.read_text() if lock_text is None else lock_text
    version_of = version_of or installed_version
    minimum = tuple(int(p) for p in ruler["python_min"].split("."))
    running = sys.version_info[: len(minimum)]
    ha_pin = lock_pins(lock_text).get("homeassistant")
    ok = report.check(
        f"interpreter is at least Python {ruler['python_min']}",
        running >= minimum,
        f"running {'.'.join(str(p) for p in running)}; "
        f"homeassistant {ha_pin or '(unpinned)'} will not install below "
        f"{ruler['python_min']} (its Requires-Python; #504)",
    )
    ok &= report.check(
        f"{LOCK.name} pins homeassistant", ha_pin is not None,
        "no `homeassistant==` line, so there is nothing to hold the installed one to",
    )
    for dist, pin in (("mypy", ruler["mypy"]), ("homeassistant", ha_pin)):
        got = version_of(dist)
        ok &= report.check(
            f"{dist} is pinned at {pin}", pin is not None and got == pin,
            f"found {got or 'nothing'}",
        )
    resolved = third_party_versions(budget, version_of)
    report.note(
        "third-party resolution (chosen by the lock, recorded not asserted)",
        ", ".join(f"{n}=={v}" for n, v in resolved.items()),
    )
    # A missing requirement is not a style question: it turns into
    # `import-not-found` errors, and the census stops describing this codebase.
    # The per-code ratchet catches that too, from the other side.
    missing = [n for n, v in resolved.items() if v == "MISSING"]
    ok &= report.check(
        "every third-party requirement is installed", not missing,
        f"{', '.join(missing)} absent; import-not-found would be non-zero",
    )
    shadows = shadowing_stubs(typed_distributions() if dists is None else dists)
    ok &= report.check(
        "no stub package shadows a typed one", not shadows,
        f"uninstall {', '.join(shadows)}: mypy reads it in place of the package's own types",
    )
    return bool(ok)


def run_mypy(budget: dict) -> tuple[int, list[str]]:
    """The issue's pinned invocation, with the stub excluded by construction.

    ``MYPYPATH`` and ``PYTHONPATH`` are stripped rather than merely unset by
    convention: ``tests/run.sh`` exports ``PYTHONPATH=$PWD/tests/hastub`` for
    every script it runs, and the whole point of this ruler is that the fake
    Home Assistant is not on the path.
    """
    env = {k: v for k, v in os.environ.items() if k not in ("MYPYPATH", "PYTHONPATH")}
    with tempfile.TemporaryDirectory() as cache:
        proc = subprocess.run(
            [
                sys.executable, "-m", "mypy",
                "--strict",
                "--warn-unused-ignores",
                "--show-error-codes",
                "--no-error-summary",
                "--no-incremental",
                "--cache-dir", cache,
                "--python-version", budget["ruler"]["python_version_flag"],
                PACKAGE_REL,
            ],
            cwd=REPO_ROOT, capture_output=True, text=True, env=env,
        )
    return proc.returncode, (proc.stdout + proc.stderr).splitlines()


def parse_errors(lines: list[str]) -> tuple[list[tuple[str, str]], int]:
    """Every ``error:`` line as (path, code), plus the total seen.

    The total is returned separately from the parsed list so guard 1 can
    compare "error lines anywhere" against "error lines under the package"
    rather than trusting one number to describe both.
    """
    parsed: list[tuple[str, str]] = []
    total = 0
    for line in lines:
        if ": error:" not in line:
            continue
        total += 1
        m = ERROR_RE.match(line)
        if m:
            parsed.append((m.group("path"), m.group("code") or "no-code"))
        else:
            parsed.append((line.split(":", 1)[0], "unparsed"))
    return parsed, total


def measure(report: Report, budget: dict) -> dict | None:
    """The census: errors, by_code and type_ignores, or None if a guard refused."""
    rc, lines = run_mypy(budget)

    # Guard 3.
    if not report.check(
        "mypy exited 0 or 1 (clean, or errors found)",
        rc in (0, 1),
        f"exit {rc}; a toolchain that dies emits one or two lines and a naive "
        f"counter reads that as a near-perfect score. First line: "
        f"{lines[0] if lines else '(no output)'}",
    ):
        return None

    parsed, total_lines = parse_errors(lines)
    under_package = [p for p in parsed if p[0].startswith(PACKAGE_REL + "/")]

    # Guard 1.
    outside = [p for p in parsed if not p[0].startswith(PACKAGE_REL + "/")]
    if not report.check(
        "production-only by construction: every error line is under "
        f"{PACKAGE_REL}/",
        not outside,
        f"{total_lines} error line(s), {len(under_package)} under the package; "
        f"{len(outside)} elsewhere, first at {outside[0][0] if outside else ''}. "
        "Error lines outside the integration mean the stub is on the path, or "
        "the toolchain itself failed to parse -- either way the count no longer "
        "describes this codebase",
    ):
        return None

    by_code: dict[str, int] = {}
    by_module: dict[str, int] = {}
    for path, code in under_package:
        by_code[code] = by_code.get(code, 0) + 1
        module = path[len(PACKAGE_REL) + 1:]
        by_module[module] = by_module.get(module, 0) + 1

    ignores, _ = count_suppressions()
    return {
        "errors": len(under_package),
        "by_code": dict(sorted(by_code.items())),
        # REPORTED, never ratcheted, and never stored in the budget file. The
        # module tranches of #303 are scoped by module and would otherwise have
        # no way to size themselves -- the pinned ruler does not run below
        # Python 3.14.2, so they cannot measure it locally (#504). A stored
        # snapshot would go stale between tranches and a ratchet on it would
        # fail an honest move of code between modules, so it rides the emitted
        # measurement and the job log, where it is always current.
        "by_module": dict(sorted(by_module.items(), key=lambda kv: (-kv[1], kv[0]))),
        "type_ignores": ignores,
        # Provenance, not a constraint. The lock chooses these versions, so
        # recording them is how a resolution change becomes visible beside the
        # number it moved instead of being invisible behind it.
        "environment": {
            "python": ".".join(str(p) for p in sys.version_info[:3]),
            "mypy": installed_version("mypy"),
            **third_party_versions(budget),
        },
    }


# ---------------------------------------------------------------------------
# the ratchet


def ratchet(report: Report, recorded: dict, measured: dict) -> list[tuple]:
    """Fail anything that grew; return the rows that IMPROVED and are unrecorded.

    The improvement rows are not decoration. Between a budget and a better
    tree the gate is not loose, it is ABSENT -- the improvement can be given
    back with nothing failing (structure.py, #350). They are also the control
    on a census transcribed by hand: a recorded number that is too high shows
    up here, loudly, on every run including the one that recorded it.
    """
    improved: list[tuple] = []

    def one(key: str, budget: int, current: int) -> None:
        if current > budget:
            report.check(
                f"{key} did not grow", False,
                f"recorded {budget}, measured {current} ({current - budget:+})",
            )
        else:
            report.check(f"{key} did not grow", True)
            if current < budget:
                improved.append((key, budget, current))

    one("errors", recorded["errors"], measured["errors"])

    codes = sorted(set(recorded["by_code"]) | set(measured["by_code"]))
    for code in codes:
        # A code absent from the record has a budget of ZERO. That is what
        # stops relabelling: errors moved into a fresh code fail on arrival
        # instead of arriving under a total that did not move.
        one(f"by_code[{code}]", recorded["by_code"].get(code, 0),
            measured["by_code"].get(code, 0))
    return improved


def report_improvements(rows: list[tuple]) -> None:
    if not rows:
        return
    print()
    print("########## %d number(s) IMPROVED and not yet recorded ##########" % len(rows))
    print("  %-32s %10s %10s %8s" % ("number", "recorded", "measured", "delta"))
    for key, budget, current in rows:
        print("  %-32s %10s %10s %8s  BETTER (lower is better)"
              % (key, budget, current, f"{current - budget:+}"))
    print()
    print("  Write it down in the PR that earned it. Until then the gate is not")
    print("  loose here, it is ABSENT, and the gain can be given back silently.")


# ---------------------------------------------------------------------------
# entry points


# ---------------------------------------------------------------------------
# guard 5: the census also runs locally, where an interpreter can produce it

# The interpreter carrying the pins. Unset is the ordinary case and costs one
# printed line. Set is CHECKED, never trusted: guard 2 runs inside the re-exec,
# so a wrong interpreter here fails this script rather than measuring something
# else and calling it the census.
PINNED_ENV = "HPO_TYPING_PYTHON"


def enabling_line() -> str:
    """What is not checked here, and the command that makes it checkable.

    Printed on every unset run rather than kept in a rule, because the seat who
    needs it is reading this output. #1091 and #1099 each carried a census
    regression past a green local gate; the pinned pair installs off Linux via
    uv, and nothing but the absence of this line stopped either seat running it.
    """
    return (
        f"the mypy census is checked only by CI's `typing` job; point {PINNED_ENV} "
        "at a pinned interpreter to check it before pushing -- `uv venv --python "
        "3.14 .venv-typing && uv pip install --python .venv-typing/bin/python -r "
        "<(python3 tests/typing_ruler.py --print-requirements)`"
    )


def pinned_census(report: Report, python: str | None) -> None:
    """Re-exec the pinned half under ``python`` and FOLD ITS EXIT STATUS IN.

    Folding it in is the point. A re-exec whose status is dropped prints the
    same red and passes the gate, which is the shape ``defect-root-cause.md``
    calls worse than no check at all.
    """
    if not python:
        report.note(f"census NOT checked here ({PINNED_ENV} unset)", enabling_line())
        return
    rc = subprocess.run(
        [python, str(Path(__file__).resolve()), "--mypy"], cwd=REPO_ROOT
    ).returncode
    report.check(
        f"the pinned census passed under {PINNED_ENV}",
        rc == 0,
        f"{python} exited {rc}; its own output is above. A non-zero exit is "
        "the census growing, or guard 2 refusing an unpinned interpreter",
    )


def _arm(python: str | None) -> tuple[int, int, str]:
    """Run ``pinned_census`` against one interpreter, captured. (checks, failures, text)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        probe = Report("guard 5 arm")
        pinned_census(probe, python)
    return probe.checks, probe.failures, buf.getvalue()


def selftest(report: Report, budget: dict) -> None:
    """Guard 5's own arms, so the dispatcher above cannot rot silently.

    Stub interpreters, not the pinned one: what is pinned here is the PLUMBING
    -- a non-zero re-exec reddens a check, a zero one does not, and the unset
    path says so out loud -- which needs no toolchain and costs two trivial
    spawns. The census itself is the re-exec's business, and CI's.

    The red arm is the check that matters and the green arm is its null
    control: a dispatcher that reddened unconditionally would pass the first
    and fail the second.
    """
    with tempfile.TemporaryDirectory() as tmp:
        stubs = {}
        for name, code in (("red", 1), ("green", 0)):
            stub = Path(tmp) / f"{name}-interpreter"
            stub.write_text(f"#!/bin/sh\nexit {code}\n")
            stub.chmod(0o755)
            stubs[name] = str(stub)
        checks, failures, _ = _arm(stubs["red"])
        report.check(
            "guard 5: a failing pinned run reddens a check here", 
            (checks, failures) == (1, 1),
            f"{checks} check(s), {failures} failure(s) from an interpreter that "
            "exits 1; the re-exec's status is not being folded in",
        )
        checks, failures, _ = _arm(stubs["green"])
        report.check(
            "guard 5: a passing pinned run does not",
            (checks, failures) == (1, 0),
            f"{checks} check(s), {failures} failure(s) from an interpreter that "
            "exits 0",
        )
    # Guard 2's EFFECT, which the stub arms above cannot see: an interpreter
    # that is not the pinned one must be refused, not measured. Asserted on an
    # unsatisfiable pin so it needs no toolchain; the passing side of the same
    # guard is exercised whenever the re-exec above actually runs.
    impossible = json.loads(json.dumps(budget))
    impossible["ruler"]["mypy"] = "0.0.0+never-installed"
    impossible["ruler"]["python_min"] = "3.0.0"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        probe = Report("guard 5 arm")
        refused = check_pins(probe, impossible)
    report.check(
        "guard 5: guard 2 refuses an unpinned interpreter rather than measuring",
        refused is False and probe.failures > 0,
        f"check_pins returned {refused!r} with {probe.failures} failure(s) "
        "against a pin nothing can satisfy; a census from an unpinned tool is "
        "not the census (#504)",
    )

    # The barrier's arms (#1583's review): every malformed spelling of each
    # recorded count is refused, and the committed budget -- the null
    # control -- is not.
    bad = {"nan": float("nan"), "inf": float("inf"), "-inf": float("-inf"),
           "null": None, "string": "0", "string-nan": "nan", "true": True,
           "negative": -1, "float": 0.5, "huge-int": 10 ** 400}
    accepted = []
    for field in ("type_ignores", "census.errors", "census.by_code"):
        for name, value in [*bad.items(), ("absent", ...)]:
            probe_budget = json.loads(json.dumps(budget))
            if field == "census.by_code":
                probe_budget.setdefault("census", {"errors": 0, "by_code": {}})
                probe_budget["census"]["by_code"]["probe-code"] = value
            else:
                node = probe_budget
                if field.startswith("census."):
                    node = probe_budget.setdefault(
                        "census", {"errors": 0, "by_code": {}})
                key = field.rsplit(".", 1)[-1]
                if value is ...:
                    node.pop(key, None)
                else:
                    node[key] = value
            if value is ... and field == "census.by_code":
                continue
            if not budget_problems(probe_budget):
                accepted.append(f"{field}={name}")
    report.check(
        "the budget barrier refuses every non-finite or malformed count",
        not accepted and budget_problems(budget) == [],
        f"accepted: {accepted}; committed budget: {budget_problems(budget)} "
        "(the null control)",
    )
    # ...and both lanes call it before comparing. Driven, not grepped: each
    # lane over a NaN budget must fail the barrier's own check. The nested
    # source lane would re-enter this selftest if its call were deleted, so
    # the drive runs once, from the outermost selftest only.
    global _BARRIER_DRIVEN
    if not _BARRIER_DRIVEN:
        _BARRIER_DRIVEN = True
        nan_budget = json.loads(json.dumps(budget))
        nan_budget["type_ignores"] = float("nan")
        unwired = []
        for lane, drive in (("source", lambda r: source_checks(r, nan_budget)),
                            ("mypy", lambda r: mypy_checks(r, nan_budget, None))):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                drive(Report(f"barrier arm, {lane} lane"))
            if "FAIL every recorded typing count" not in buf.getvalue():
                unwired.append(lane)
        report.check(
            "and both lanes refuse a NaN budget before comparing",
            not unwired,
            f"lane(s) that compared a NaN type_ignores: {unwired}",
        )

    # The lock check's null control: a budget no lock can agree with.
    report.check(
        "the lock check refuses a lock that disagrees with the budget",
        bool(lock_disagreements(impossible, LOCK.read_text())),
        "a mypy pin of 0.0.0+never-installed matched the committed lock",
    )

    # Guard 2's second pin is the installed homeassistant, held to the lock's
    # own line. Injected lock text and lookup, so no toolchain is needed.
    pinned = json.loads(json.dumps(budget))
    pinned["ruler"]["python_min"] = "3.0.0"
    pin_lock = "homeassistant==2030.1.2 \\\n"

    def guard2(installed: str | None, lock_text: str = pin_lock, **dists: bool) -> bool | str:
        def version_of(dist):
            return {"mypy": pinned["ruler"]["mypy"],
                    "homeassistant": installed}.get(dist, "1.0.0")
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                return check_pins(Report("guard 2 arm"), pinned,
                                  lock_text=lock_text, version_of=version_of,
                                  dists={k.replace("_", "-"): v for k, v in dists.items()})
            except KeyError as exc:
                return f"KeyError {exc}"

    got = (guard2("2030.1.2"), guard2("2030.1.3"), guard2(None),
           guard2("2030.1.2", "mypy==1 \\\n"))
    report.check(
        "guard 2 accepts the lock's homeassistant and refuses another, none, "
        "or a lock without the pin",
        got == (True, False, False, False),
        f"equal, differing, missing, unpinned lock gave {got}",
    )
    stubs = (guard2("2030.1.2", homeassistant=True, homeassistant_stubs=False),
             guard2("2030.1.2", homeassistant=False, homeassistant_stubs=False),
             guard2("2030.1.2", homeassistant_stubs=False), guard2("2030.1.2", homeassistant=True))
    report.check(
        "guard 2 refuses a stub package beside a typed one, and only that (#5085)",
        stubs == (False, True, True, True),
        f"shadowing, beside an untyped one, alone, none gave {stubs}",
    )
    lines = requirement_lines(budget)
    report.check(
        "the requirement lines name homeassistant unversioned and no stubs package",
        "homeassistant" in lines
        and not any(_dist_key(x).startswith("homeassistant-stubs") for x in lines),
        f"{lines}",
    )
    ruler = budget["ruler"]
    held = [k for k in ruler if _dist_key(k).startswith("homeassistant")]
    held += [n for n in ruler["third_party"]
             if n.startswith("homeassistant") and n != "homeassistant"]
    report.check(
        "the ruler block holds no versioned homeassistant, so an HA bump "
        "leaves the budget file alone",
        not held and "homeassistant" in ruler["third_party"],
        f"versioned: {held}; third_party: {ruler['third_party']}",
    )

    checks, failures, text = _arm(None)
    report.check(
        f"guard 5: unset prints how to enable it and fails nothing",
        (checks, failures) == (0, 0)
        and PINNED_ENV in text
        and "--print-requirements" in text,
        f"{checks} check(s), {failures} failure(s); text={text.strip()[:120]!r}. "
        "An empty or silent unset path is the state #1091 and #1099 were pushed in",
    )


def source_checks(report: Report, budget: dict) -> None:
    if budget_refused(report, budget):
        return
    ignores, where = count_suppressions()
    for line in where[:20]:
        report.note("suppression", line)
    budgeted = budget["type_ignores"]
    if ignores > budgeted:
        report.check(
            "type_ignores did not grow", False,
            f"recorded {budgeted}, measured {ignores} ({ignores - budgeted:+}). "
            "--warn-unused-ignores cannot catch this: a live ignore is a USED "
            "ignore, and it never sees a `# mypy:` directive or no_type_check "
            "at all. Annotate instead, or record the increase deliberately",
        )
    else:
        report.check("type_ignores did not grow", True)
        if ignores < budgeted:
            report_improvements([("type_ignores", budgeted, ignores)])

    drift = lock_disagreements(budget, LOCK.read_text())
    report.check(
        "the typing job's hashed lock installs the recorded pins",
        not drift,
        "; ".join(drift) + f". Regenerate {LOCK.name} with the command in its header",
    )

    # Guard 4.
    surfaces = find_suppression_surfaces()
    report.check(
        "no mypy configuration exists to suppress error codes from",
        not surfaces,
        f"found {', '.join(surfaces)}; a mypy section or a stub shadowing a "
        "module drives the count down with zero improvement, and errors, "
        "by_code and type_ignores all move the approving way while it happens",
    )

    census = budget.get("census")
    if census is None:
        report.note(
            "census not recorded yet",
            "the `typing` CI job produces it; this lane owns type_ignores only",
        )
    else:
        report.note(
            "census recorded",
            f"{census['errors']} errors across {len(census['by_code'])} codes "
            f"at {str(census.get('recorded_at', '?'))[:12]}",
        )

    # Guard 5. The census itself, when this box can honestly produce it, and a
    # printed line naming what is unchecked when it cannot.
    selftest(report, budget)
    pinned_census(report, os.environ.get(PINNED_ENV))


def mypy_checks(report: Report, budget: dict, emit: str | None) -> None:
    if budget_refused(report, budget):
        return
    if not check_pins(report, budget):
        print()
        print("REFUSING to measure. A count from an unpinned tool is not the")
        print("census (#504). Install exactly what --print-requirements names.")
        return

    measured = measure(report, budget)
    if measured is None:
        return

    if emit:
        Path(emit).write_text(json.dumps(measured, indent=1) + "\n")
        print(f"\nmeasurement written to {emit}")

    # Printed on every run, passing or failing. It is what a module tranche of
    # #303 sizes itself against, and it is never recorded, so the log and the
    # artifact are the only places it exists.
    print("\n########## errors by module (reported, not ratcheted) ##########")
    for module, n in measured["by_module"].items():
        print("  %-32s %4d" % (module, n))

    census = budget.get("census")
    if census is None:
        report.check(
            "the census is recorded", False,
            "this ruler has never recorded its numbers, so nothing is ratcheted",
        )
        print()
        print("########## the census, measured here ##########")
        print("  errors        %d" % measured["errors"])
        print("  type_ignores  %d" % measured["type_ignores"])
        print("  by code:")
        for code, n in measured["by_code"].items():
            print("    %-24s %4d" % (code, n))
        print()
        print("  Record it by putting this in tests/typing_budgets.json as")
        print('  "census", then commit. The ratchet enforces it from the next run:')
        print()
        block = dict(measured)
        # type_ignores has its own top-level key; by_module is never stored.
        block.pop("type_ignores", None)
        block.pop("by_module", None)
        block["recorded_at"] = head_sha()
        for line in json.dumps(block, indent=2).splitlines():
            print("    " + line)
        return

    improved = ratchet(report, census, measured)
    ignores_budget = budget["type_ignores"]
    if measured["type_ignores"] > ignores_budget:
        report.check(
            "type_ignores did not grow", False,
            f"recorded {ignores_budget}, measured {measured['type_ignores']}",
        )
    else:
        report.check("type_ignores did not grow", True)
        if measured["type_ignores"] < ignores_budget:
            improved.append(("type_ignores", ignores_budget, measured["type_ignores"]))
    report_improvements(improved)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--mypy", action="store_true",
        help="run the pinned ruler and ratchet all three numbers "
             "(needs the pinned toolchain; the `typing` CI job runs this)",
    )
    ap.add_argument(
        "--print-requirements", action="store_true",
        help="print the pins as pip requirement lines and exit",
    )
    ap.add_argument("--emit", metavar="PATH", help="write the measurement as JSON")
    ap.add_argument(
        "--stable-ha", metavar="VERSION",
        help="refuse a lock whose homeassistant pin is behind VERSION, the "
             "release the nightly-ha stable arm resolved (empty: a warning, exit 0)",
    )
    ap.add_argument(
        "--grace-hours", type=float, default=0.0, metavar="HOURS",
        help="notice (exit 0) when behind by <= HOURS; refuse (exit 1) past HOURS",
    )
    ap.add_argument(
        "--image-created", default="", metavar="ISO",
        help="RFC 3339 fallback timestamp from the stable container image when PyPI is unreadable",
    )
    ap.add_argument(
        "--published-at", default="", metavar="ISO",
        help="explicit RFC 3339 release publish timestamp (bypasses PyPI lookup)",
    )
    args = ap.parse_args()

    if args.stable_ha is not None:
        status, why = stable_pin_status(
            LOCK.read_text(),
            args.stable_ha,
            grace_hours=args.grace_hours,
            published_at=args.published_at or None,
            image_created=args.image_created or None,
        )
        prefix = {"ok": "ok   ", "unread": "::warning::", "grace": "::notice::", "behind": "::error::"}[status]
        print(prefix + why)
        return 1 if status == "behind" else 0

    budget = budgets()

    if args.print_requirements:
        print("\n".join(requirement_lines(budget)))
        return 0

    if args.mypy:
        ruler = budget["ruler"]
        ha_pin = lock_pins(LOCK.read_text()).get("homeassistant", "unpinned")
        report = Report(
            f"typing ruler (mypy {ruler['mypy']}, homeassistant {ha_pin}, stub-free)"
        )
        mypy_checks(report, budget, args.emit)
        return report.close("typing-ruler checks")

    report = Report("typing ruler, source-only (no toolchain needed)")
    source_checks(report, budget)
    return report.close("typing-ruler source checks")


if __name__ == "__main__":
    sys.exit(main())
