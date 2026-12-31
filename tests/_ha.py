import sys
from pathlib import Path
class R:
    n=0;bad=[]
    @staticmethod
    def section(*a): pass
    @staticmethod
    def check(name,ok,detail=''):
        R.n+=1
        if not ok: R.bad.append(name)
import subprocess
import json
import re
import os
import tempfile
from pathlib import Path
import yaml as _yaml
def _workflow_job(text: str, name: str) -> str:
    """One job's YAML block, so a wiring check cannot match a sibling job."""
    start = text.index(f"\n  {name}:\n") + 1
    nxt = re.compile(r"^  [A-Za-z][\w-]*:", re.M).search(
        text, text.index("\n", start) + 1)
    return text[start:nxt.start()] if nxt else text[start:]
import tempfile as _tempfile
_GHA_RUN = ["bash", "-e", "-c"]
_EX_SHELLS = {None, "bash", "sh"}
_EX_SAFE = re.compile(
    r"^(if|elif|while|until)\b|^!|\|\||&&|"
    r"(^|\s)(then|do|else|\{|\()$|^(fi|done|esac|\}|\))\b|^(else|then|do)\b")
_EX_TEST_HEAD = re.compile(r"^(if|while|until)\s+(!\s*)?(?=\[|test\b|\(\()")
_EX_READER = re.compile(r"^(\w+=|case\b|\[|\[\[|\(\(|test\b|echo\b|printf\b|exit\b|return\b|local\b)")
def _ex_run_blocks(root: Path):
    """(file, job, step, run text) for every errexit `run:` block under root."""
    for f in sorted([*(root / ".github" / "workflows").glob("*.yml"),
                     *(root / ".github" / "actions").glob("*/action.yml")]):
        doc = _yaml.safe_load(f.read_text()) or {}
        wdef = ((doc.get("defaults") or {}).get("run") or {}).get("shell")
        jobs = doc.get("jobs") or {}
        if "runs" in doc:  # a composite action
            jobs = {"(composite)": {"steps": (doc["runs"] or {}).get("steps") or []}}
        for jname, job in jobs.items():
            jdef = (((job or {}).get("defaults") or {}).get("run") or {}).get("shell", wdef)
            for i, step in enumerate((job or {}).get("steps") or []):
                if "run" in step and step.get("shell", jdef) in _EX_SHELLS:
                    yield (f.relative_to(root).as_posix(), jname,
                           step.get("name") or f"step {i}", str(step["run"]))
def _ex_hazards(text: str) -> "tuple[int, list[str]]":
    """(`$?` reads examined, the reads errexit makes dead) in one errexit block:
    comment lines dropped, continuations joined, the producer the statement
    before the read on its line, else the line before."""
    lines, cur = [], ""
    for raw in text.split("\n"):
        s = raw.strip()
        if not cur and (not s or s.startswith("#")):
            continue
        if s.endswith("\\"):
            cur += s[:-1] + " "
            continue
        lines.append((cur + s).strip())
        cur = ""
    if cur:
        lines.append(cur.strip())
    reads, hits, errexit, prev = 0, [], True, ""
    for line in lines:
        if re.match(r"^set\s+(\+e\b|\+o\s+errexit\b)", line):
            errexit = False
        elif re.match(r"^set\s+(-[a-z]*e|-o\s+errexit\b)", line):
            errexit = True
        for m in re.finditer(r"\$\?", line):
            reads += 1
            head = line[:m.start()]
            cut = head.rfind(";")
            whole = head[:cut].strip() if cut >= 0 else prev
            producer = whole.split(";")[-1].strip()
            stmt = _EX_TEST_HEAD.sub("", head[cut + 1:].strip())
            if (errexit and whole and not _EX_SAFE.search(producer)
                    and not _EX_SAFE.search(stmt) and (not stmt or _EX_READER.match(stmt))):
                hits.append(f"`{producer[:90]}` then `{line[:60]}`")
        prev = line
    return reads, hits
import mutation_table as _mut
_RCH_DRIVER = """\
import os, subprocess, sys
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import fx
fx.hit()
child = ("import os, sys, time; sys.path.insert(0, os.getcwd()); "
         "from custom_components.heatpump_optimizer import fx; fx.child_only(); "
         "sys.stdout.write('x'); sys.stdout.flush(); time.sleep(60)")
env = None
if os.environ.get("RCH_STRIP"):
    env = {k: v for k, v in os.environ.items() if k != "HPO_REACH_OUT"}
if os.environ.get("RCH_PATH"):
    env = {**os.environ, "PYTHONPATH": os.getcwd()}
p = subprocess.Popen([sys.executable, "-c", child], stdout=subprocess.PIPE,
                     env=env, close_fds=not os.environ.get("RCH_NOCLOSE"))
p.stdout.read(1)
p.kill()
p.wait()
if os.environ.get("RCH_READ"):
    open(fx.__file__).read()
if os.environ.get("RCH_FORK"):
    pid = os.fork()
    if pid == 0:
        fx.missed()
        os._exit(0)
    os.waitpid(pid, 0)
if os.environ.get("RCH_GIT"):
    subprocess.run(["git", "--version"], capture_output=True)
if os.environ.get("RCH_SPAWN"):
    import shutil
    os.waitpid(os.posix_spawn(shutil.which("git"), ["git", "--version"],
                              os.environ), 0)
sys.exit(int(os.environ.get("RCH_RC", "0")))
"""
_RCH_FX = "def hit():\n    return 1\n\n\ndef missed():\n    return 2\n\n\ndef child_only():\n    return 3\n"
_RCH_REL = "custom_components/heatpump_optimizer/fx.py"
def _rch_run(**env: str):
    with tempfile.TemporaryDirectory() as _d:
        _t = Path(_d)
        (_t / "custom_components/heatpump_optimizer").mkdir(parents=True)
        (_t / "custom_components/__init__.py").write_text("")
        (_t / "custom_components/heatpump_optimizer/__init__.py").write_text("")
        (_t / _RCH_REL).write_text(_RCH_FX)
        (_t / "driver.py").write_text(_RCH_DRIVER)
        _run, _reach = _mut.traced_baseline(
            _mut.run_script, "driver.py", _t, 120, [],
            {f"RCH_{k}": v for k, v in env.items()})
        return _run, _reach, _mut.executable_lines(_t / _RCH_REL)
_r, _x, _e = _rch_run(FORK="1")
_FFZ_ROOT = Path(__file__).resolve().parents[1]
import ast as _ffz_ast
def _ffz_stmt(text, name):
    """(first line, last line, source) of the one top-level def or class `name` in `text`."""
    (node,) = [n for n in _ffz_ast.parse(text).body
               if isinstance(n, (_ffz_ast.FunctionDef, _ffz_ast.ClassDef)) and n.name == name]
    return node.lineno, node.end_lineno, "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
_FFZ_PLAN_PATH = "tests/features_plan.py"
_FFZ_PLAN = (_FFZ_ROOT / _FFZ_PLAN_PATH).read_text()
_ffz_arb_first, _ffz_arb_last, _ = _ffz_stmt(_FFZ_PLAN, "_DsArb")
# --- HA typing-lock bumper (decision 0011, post-v12) -------------------------
R.section("HA typing-lock bumper (decision 0011, post-v12)")
import importlib.util as _htb_util  # noqa: E402
import io as _htb_io  # noqa: E402
import urllib.error as _htb_uerr  # noqa: E402
from datetime import datetime as _htb_dt, timedelta as _htb_td, timezone as _htb_tz  # noqa: E402

_htb_spec = _htb_util.spec_from_file_location(
    "ha_typing_bump",
    Path(__file__).resolve().parents[1] / "tools" / "ci" / "ha_typing_bump.py",
)
_htb = _htb_util.module_from_spec(_htb_spec)
_htb_spec.loader.exec_module(_htb)

_HTB_WF_PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ha-typing-bump.yml"
_HTB_WF_TEXT = _HTB_WF_PATH.read_text(encoding="utf-8")
_HTB_WF_DOC = _yaml.safe_load(_HTB_WF_TEXT) or {}


def _htb_wf_defects(text: str) -> list[str]:
    out: list[str] = []
    doc = _yaml.safe_load(text) or {}
    if doc.get("permissions") != {}:
        out.append(f"top-level permissions={doc.get('permissions')!r}, want {{}}")
    on = doc.get(True) or doc.get("on") or {}
    if set(on) != {"schedule", "workflow_dispatch"}:
        out.append(f"triggers={sorted(on)}, want schedule+workflow_dispatch")
    jobs = doc.get("jobs") or {}
    if set(jobs) != {"withdraw", "prepare", "check", "publish"}:
        out.append(f"jobs={sorted(jobs)}, want withdraw+prepare+check+publish")
        return out
    prep_txt, check_txt = _workflow_job(text, "prepare"), _workflow_job(text, "check")
    pub_txt = _workflow_job(text, "publish")
    wd = jobs["withdraw"]
    if wd.get("needs") or wd.get("if") != "github.ref == 'refs/heads/main'":
        out.append("withdraw must run in every run on main")
    if jobs["publish"].get("needs") != ["withdraw", "prepare", "check"] or any(
            f"needs.{j}.result == 'success'" not in pub_txt for j in ("withdraw", "check")):
        out.append("publish must follow a withdrawal and a check that succeeded")
    # Only `check` runs the new lock, and all it hands on is mypy's exit code.
    order = [str(s.get("id") or s.get("name") or s.get("uses")) for s in jobs["prepare"]["steps"]]
    if order[-2:] != ["seal", "upload"] or prep_txt.count("pip install") != 1 \
            or prep_txt.index("pip install") > prep_txt.index("ha_typing_bump.py compile") \
            or "--mypy" in prep_txt or "cache:" in prep_txt:
        out.append("prepare must seal the lock last, install main's lock alone and restore no cache")
    if set(jobs["check"].get("outputs") or {}) != {"mypy_rc"} or "upload-artifact" in check_txt:
        out.append("check must hand on mypy's exit code alone")
    if jobs["check"].get("needs") != ["prepare"] or any(
            t.count("artifact-ids: ${{ needs.prepare.outputs.lock_artifact }}") != 1
            for t in (check_txt, pub_txt)):
        out.append("check and publish must take prepare's own artifact by id")
    if sorted(set(re.findall(r"needs\.check\.\S+", pub_txt))) != ["needs.check.outputs.mypy_rc", "needs.check.result"]:
        out.append("publish reads more of check than its result and mypy's exit code")
    if "cache:" in pub_txt or "cache:" in _workflow_job(text, "withdraw"):
        out.append("a job with secrets must restore no cache")
    mints = [re.findall(r"^ *mint_token (.*)$", t, re.M) for t in (_workflow_job(text, "withdraw"), pub_txt)]
    if mints != [["\"$REPO\" '{\"pull_requests\":\"write\"}'"],
                 ["\"$REPO\" '{\"contents\":\"write\",\"pull_requests\":\"write\"}'",
                  "\"$REPO\" '{\"pull_requests\":\"write\"}'"]]:
        out.append(f"tokens are not narrowed to their step: {mints}")
    if any("secrets." in t or "\n    environment:" in t for t in (prep_txt, check_txt)):
        out.append("prepare and check must hold zero secrets and no environment")
    if "--out tests/requirements-typing.txt" not in prep_txt:
        out.append("prepare must compile in-place to tests/requirements-typing.txt")
    if "github.ref == 'refs/heads/main'" not in pub_txt:
        out.append("publish missing refs/heads/main guard")
    if "environment: record-writer" not in pub_txt:
        out.append("publish missing main-only environment")
    if "persist-credentials: false" not in pub_txt:
        out.append("publish checkout missing persist-credentials: false")
    if "--force-with-lease=refs/heads/chore/ha-typing-bump:" not in pub_txt:
        out.append("publish missing --force-with-lease push")
    if 'for d in "$A" "$B"; do [ -z "$d" ] || PRIV=$d mint_cleanup; done' not in pub_txt:
        out.append("publish missing A/B mint_cleanup revocation loop")
    if 'git show "$PR_HEAD:tests/requirements-typing.txt"' not in pub_txt:
        out.append("publish arm-only path missing PR_HEAD lock extraction")
    if "verify-bundle" not in pub_txt or "ha_typing_bump.py land" not in pub_txt:
        out.append("publish missing independent verify-bundle / land")
    if "gh pr ready " not in pub_txt or "gh pr ready --undo" not in pub_txt:
        out.append("publish missing GraphQL gh pr ready / --undo transitions")
    if "gh pr merge" in pub_txt or "enablePullRequestAutoMerge" in pub_txt:
        out.append("publish must arm no auto-merge")
    if "checks: read" not in pub_txt:
        out.append("publish cannot read gate")
    return out


_HTB_WF_PLANTS = {
    "secrets in prepare": _HTB_WF_TEXT.replace(
        "TARGET: ${{ steps.target.outputs.version }}",
        "TARGET: ${{ secrets.HPO_RECORD_PEM }}",
        1,
    ),
    "drop main guard on publish": _HTB_WF_TEXT.replace(
        "github.ref == 'refs/heads/main'", "true", 1
    ),
    "drop A/B mint_cleanup": _HTB_WF_TEXT.replace(
        'for d in "$A" "$B"; do [ -z "$d" ] || PRIV=$d mint_cleanup; done', "true", 1
    ),
    "drop arm-only PR_HEAD bytes": _HTB_WF_TEXT.replace(
        'git show "$PR_HEAD:tests/requirements-typing.txt"', 'cp "$BUNDLE/requirements-typing.txt"', 1
    ),
    "arms auto-merge": _HTB_WF_TEXT.replace(
        "gh pr ready --undo", 'gh pr merge --auto "$PR_NUM"; gh pr ready --undo', 1
    ),
    "author token whole": _HTB_WF_TEXT.replace(""" '{"contents":"write","pull_requests":"write"}'""", "", 1),
    "withdraw waits for prepare": _HTB_WF_TEXT.replace(
        "  withdraw:\n", "  withdraw:\n    needs: [prepare]\n", 1),
    "publish without withdraw": _HTB_WF_TEXT.replace(
        "needs.withdraw.result == 'success'", "true", 1),
    "publish without check": _HTB_WF_TEXT.replace("needs.check.result == 'success'", "true", 1),
    "prepare restores a cache": _HTB_WF_TEXT.replace(
        '          python-version: "3.14"\n', '          python-version: "3.14"\n          cache: pip\n', 1),
    "prepare installs the new lock": _HTB_WF_TEXT.replace(
        "          base=$(cat ", "          pip install -r tests/requirements-typing.txt\n          base=$(cat ", 1),
    "check hands on a lock": _HTB_WF_TEXT.replace(
        "      mypy_rc: ${{ steps.mypy.outputs.rc }}\n",
        "      mypy_rc: ${{ steps.mypy.outputs.rc }}\n      lock_sha256: x\n", 1),
    "publish takes the artifact by name": _HTB_WF_TEXT.replace(
        "          artifact-ids: ${{ needs.prepare.outputs.lock_artifact }}\n          path: ${{ runner.temp }}/bundle",
        "          name: ha-typing-bump-lock\n          path: ${{ runner.temp }}/bundle"),
}
_HTB_WF_MISSED = [k for k, v in _HTB_WF_PLANTS.items() if v == _HTB_WF_TEXT or not _htb_wf_defects(v)]
_HTB_EX_DEFECTS = [
    f"{st}: {bad}"
    for _, _, st, run in _ex_run_blocks(Path(__file__).resolve().parents[1])
    if "ha-typing-bump" in st or run in _HTB_WF_TEXT
    for _, bad in [_ex_hazards(run)]
    if bad
]
R.check(
    "ha-typing-bump.yml satisfies privilege-split, CI-17, #1548, _ex_scan, token revocation, no auto-merge, and PR_HEAD bytes (with planted mutants)",
    _htb_wf_defects(_HTB_WF_TEXT) == []
    and _HTB_WF_MISSED == []
    and _HTB_EX_DEFECTS == [],
    f"defects={_htb_wf_defects(_HTB_WF_TEXT)} missed_plants={_HTB_WF_MISSED} ex={_HTB_EX_DEFECTS}",
)

# 2. check-release & verify-bundle cooldown / sdist / race / yanked matrix
_HTB_NOW = _htb_dt(2026, 12, 30, 12, 0, 0, tzinfo=_htb_tz.utc)
_HTB_H64 = "a" * 64
_HTB_H64B = "b" * 64
_HTB_BUDGET = {
    "ruler": {
        "mypy": "2.4.1",
        "homeassistant_stubs": "2026.9.3",
        "python_min": "3.14.2",
        "python_version_flag": "3.14",
        "third_party": ["aiohttp"],
    }
}
_HTB_OLD = (
    "# Typing lock header (no equals-equals comments)\n\n"
    f"aiohttp==3.14.5 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"homeassistant==2026.12.4 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"homeassistant-stubs==2026.9.3 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"mypy==2.4.1 \\\n    --hash=sha256:{_HTB_H64}\n"
)
_HTB_NEW_PURE = _HTB_OLD.replace("homeassistant==2026.12.4", "homeassistant==2026.12.5")
_HTB_NEW_TRANS = _HTB_NEW_PURE.replace("aiohttp==3.14.5", "aiohttp==3.14.6")
_HTB_NEW_SDIST = (
    _HTB_NEW_PURE
    + f"newpkg==1.0.0 \\\n    --hash=sha256:{_HTB_H64B}\n"
)


class _HtbResp:
    def __init__(self, status: int, body: dict):
        self.status = status
        self._raw = json.dumps(body).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False


def _htb_opener(routes: dict):
    def _open(req, timeout=15):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        entry = routes.get(url)
        if entry is None:
            raise _htb_uerr.HTTPError(url, 404, "not found", {}, _htb_io.BytesIO(b""))
        code, body = entry
        if code >= 400:
            raise _htb_uerr.HTTPError(url, code, "err", {}, _htb_io.BytesIO(b""))
        return _HtbResp(code, body)
    return _open


def _pypi_body(age_h: float, *, wheel: bool = True, yanked: bool = False, requires: list | None = (),
               digest: str = _HTB_H64):
    ts = (_HTB_NOW - _htb_td(hours=age_h)).isoformat().replace("+00:00", "Z")
    urls = [{"packagetype": "sdist", "filename": "x-1.tar.gz", "upload_time_iso_8601": ts, "yanked": yanked, "digests": {"sha256": digest}}]
    if wheel:
        urls.append({"packagetype": "bdist_wheel", "filename": "x-1-py3-none-any.whl", "upload_time_iso_8601": ts, "yanked": yanked, "digests": {"sha256": digest}})
    requires = None if requires is None else list(requires)
    return {"info": {"yanked": yanked, "requires_dist": requires}, "urls": urls}


_HA_URL = "https://pypi.org/pypi/homeassistant/2026.12.5/json"
_GH_URL = "https://api.github.com/repos/home-assistant/core/releases/tags/2026.12.5"
_AIO_URL = "https://pypi.org/pypi/aiohttp/3.14.6/json"
_NEW_URL = "https://pypi.org/pypi/newpkg/1.0.0/json"

_cr_404 = _htb.check_release(_HTB_OLD, "2026.12.5", opener=_htb_opener({}))[0]
_cr_ok = _htb.check_release(_HTB_OLD, "2026.12.4", opener=_htb_opener({}))[0]
_cr_ready = _htb.check_release(_HTB_OLD, "2026.12.5", opener=_htb_opener({_HA_URL: (200, _pypi_body(1))}))[0]
_base_sha = _htb.sha256_text(_HTB_OLD)

_vb_race = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_PURE, "0" * 64, _HTB_BUDGET, "2026.12.5", now=_HTB_NOW, opener=_htb_opener({}))[0]
_vb_yank = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_PURE, _base_sha, _HTB_BUDGET, "2026.12.5", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(10, yanked=True))}))
_vb_tri_ok = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_PURE, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="2026.12.5", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(7)), _GH_URL: (200, {})}))
_vb_single_wait = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_PURE, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(7))}))
_vb_single_ok = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_PURE, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(25))}))
_vb_trans_71 = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_TRANS, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="2026.12.5", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(80)), _GH_URL: (200, {}), _AIO_URL: (200, _pypi_body(71))}))
_vb_trans_73 = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_TRANS, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="2026.12.5", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(80)), _GH_URL: (200, {}), _AIO_URL: (200, _pypi_body(73))}))
_vb_sdist = _htb.verify_bundle(_HTB_OLD, _HTB_NEW_SDIST, _base_sha, _HTB_BUDGET, "2026.12.5", docker_ver="2026.12.5", now=_HTB_NOW, opener=_htb_opener({_HA_URL: (200, _pypi_body(80, requires=["newpkg"])), _GH_URL: (200, {}), _NEW_URL: (200, _pypi_body(80, wheel=False, digest=_HTB_H64B))}))

R.check(
    "ha_typing_bump check-release and verify-bundle enforce PyPI wait, base-SHA race (exit 4), yanked refusal, new-sdist detection, and 6h/24h/72h cooldown tiers",
    (_cr_404, _cr_ok, _cr_ready) == ("waiting-pypi", "up-to-date", "ready")
    and _vb_race == 4
    and _vb_yank[0] == 1 and _vb_yank[1]["status"] == "invalid"
    and _vb_tri_ok[0] == 0 and _vb_tri_ok[1]["triple_origin"] is True and _vb_tri_ok[1]["cooldown_ok"] is True
    and _vb_single_wait[0] == 0 and _vb_single_wait[1]["triple_origin"] is False and _vb_single_wait[1]["cooldown_ok"] is False
    and _vb_single_ok[0] == 0 and _vb_single_ok[1]["cooldown_ok"] is True
    and _vb_trans_71[0] == 0 and _vb_trans_71[1]["cooldown_ok"] is False
    and _vb_trans_73[0] == 0 and _vb_trans_73[1]["cooldown_ok"] is True
    and _vb_sdist[0] == 0 and _vb_sdist[1]["new_sdist_only"] == ["newpkg==1.0.0"],
    f"cr={(_cr_404, _cr_ok, _cr_ready)} race={_vb_race} yank={_vb_yank[0]} "
    f"tri={_vb_tri_ok[1]['cooldown_ok']} s7={_vb_single_wait[1]['cooldown_ok']} s25={_vb_single_ok[1]['cooldown_ok']} "
    f"t71={_vb_trans_71[1]['cooldown_ok']} t73={_vb_trans_73[1]['cooldown_ok']} sdist={_vb_sdist[1]['new_sdist_only']}",
)

# 3. Lock postprocess: orjson stripping + byte-identical header + stale-hash refusal
_PP_WITH_M = (
    f"aiohttp==3.14.5 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"homeassistant==2026.12.5 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"homeassistant-stubs==2026.9.3 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"meteorjson-orjson==3.13.0 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"mypy==2.4.1 \\\n    --hash=sha256:{_HTB_H64}\n"
    f"orjson==3.13.0 \\\n    --hash=sha256:{_HTB_H64}\n"
)
_PP_NO_M = _PP_WITH_M.replace(f"meteorjson-orjson==3.13.0 \\\n    --hash=sha256:{_HTB_H64}\n", "")
_pp_stripped = _htb.postprocess_lock(_HTB_OLD, _PP_WITH_M, _HTB_BUDGET, "2026.12.5")
_pp_kept = _htb.postprocess_lock(_HTB_OLD, _PP_NO_M, _HTB_BUDGET, "2026.12.5")
_pp_bad_hdr = False
try:
    _htb.postprocess_lock("# bad aiohttp==3.14.5\n\n" + _HTB_OLD.split("\n\n", 1)[1], _PP_WITH_M, _HTB_BUDGET, "2026.12.5")
except ValueError:
    _pp_bad_hdr = True
R.check(
    "ha_typing_bump postprocess_lock strips orjson iff meteorjson-orjson is present, keeps header byte-identical, and refuses stale-hash comments",
    not re.search(r"^orjson==", _pp_stripped, re.M)
    and bool(re.search(r"^meteorjson-orjson==", _pp_stripped, re.M))
    and bool(re.search(r"^orjson==", _pp_kept, re.M))
    and _htb.split_lock(_pp_stripped)[0] == _htb.split_lock(_HTB_OLD)[0]
    and _pp_bad_hdr is True,
    f"stripped_has_orjson={'orjson==3.13.0' in _pp_stripped} kept_has_orjson={'orjson==3.13.0' in _pp_kept} bad_hdr={_pp_bad_hdr}",
)

# 4. One refused case per condition, each asserting the text that names it
_HTB_HEAD = "1" * 40
_HTB_REPO = "tvofi/heatpump_optimizer"
_HTB_PR = {
    "number": 9999,
    "state": "open",
    "draft": False,
    "mergeable": True,
    "user": {"login": "hpo-author[bot]", "type": "Bot", "id": 331381602},
    "head": {"ref": "chore/ha-typing-bump", "sha": _HTB_HEAD, "repo": {"full_name": _HTB_REPO}},
    "base": {"ref": "main", "repo": {"full_name": _HTB_REPO}},
}
_HTB_FILES = [{"filename": "tests/requirements-typing.txt", "status": "modified", "previous_filename": None}]
_HTB_CO = "/.github/workflows/ @tvofi\n/tests/requirements-build.txt @tvofi\n"
_HTB_OK_REP = _vb_tri_ok[1]
_HTB_OK = {
    "pr": _HTB_PR, "files": _HTB_FILES, "commits": [{"sha": _HTB_HEAD}], "old_lock": _HTB_OLD,
    "new_lock": _HTB_NEW_PURE, "budget": _HTB_BUDGET, "codeowners_text": _HTB_CO, "report": _HTB_OK_REP,
    "mypy_rc": 0, "automerge_var": "on", "repo": _HTB_REPO, "head": _HTB_HEAD,
    "checked_lock": _HTB_NEW_PURE,
}


def _htb_va(**change):
    return _htb.verify_automerge(**{**_HTB_OK, **change})


def _htb_pr(**change):
    return {**_HTB_PR, **change}


def _htb_lock(text):
    return {"new_lock": text, "checked_lock": text}


def _htb_rep(**change):
    return {"report": {**_HTB_OK_REP, **change}}


_HTB_NOBLANK = _HTB_NEW_PURE.replace("\n\n", "\n")
_HTB_STALE = _HTB_NEW_PURE.replace("(no equals-equals comments)", "aiohttp==1.0")
_HTB_HDR = _HTB_NEW_PURE.replace("# Typing lock header", "# Another header")
_HTB_BUDGET2 = {"ruler": {**_HTB_BUDGET["ruler"], "mypy": "9.9.9"}}
_HTB_OTHER = {"full_name": "someone/fork"}
_HTB_REFUSALS = {
    "payload": ({"pr": None, "commits": []}, "payload is not an object"),
    "author login": ({"pr": _htb_pr(user={**_HTB_PR["user"], "login": "x"})}, "author is"),
    "author type": ({"pr": _htb_pr(user={**_HTB_PR["user"], "type": "User"})}, "author is"),
    "author id": ({"pr": _htb_pr(user={**_HTB_PR["user"], "id": 1})}, "author is"),
    "head ref": ({"pr": _htb_pr(head={**_HTB_PR["head"], "ref": "x"})}, "-> main within"),
    "base ref": ({"pr": _htb_pr(base={**_HTB_PR["base"], "ref": "x"})}, "-> main within"),
    "head repo": ({"pr": _htb_pr(head={**_HTB_PR["head"], "repo": _HTB_OTHER})}, "-> main within"),
    "base repo": ({"pr": _htb_pr(base={**_HTB_PR["base"], "repo": _HTB_OTHER})}, "-> main within"),
    "state": ({"pr": _htb_pr(state="closed")}, "state is"),
    "draft": ({"pr": _htb_pr(draft=True)}, "draft is"),
    "mergeable": ({"pr": _htb_pr(mergeable=False)}, "conflicts with main"),
    "second file": ({"files": _HTB_FILES + [{"filename": "a", "status": "modified"}]}, "diff is not"),
    "no commits": ({"commits": []}, "commit list is empty"),
    "other commit": ({"commits": [{"sha": "2" * 40}, {"sha": _HTB_HEAD}]}, "not every PR commit matches"),
    "head moved": ({"head": "2" * 40}, "is not the head whose lock was read"),
    "unchecked lock": ({"checked_lock": _HTB_NEW_TRANS}, "differs from the lock mypy checked"),
    "owners unread": ({"codeowners_text": None}, "CODEOWNERS check failed"),
    "owned": ({"codeowners_text": _HTB_CO + "/tests/requirements-typing.txt @tvofi\n"}, "is code-owned"),
    "header": (_htb_lock(_HTB_HDR), "header is not main's"),
    "split": (_htb_lock(_HTB_NOBLANK), "no blank line"),
    "stale hash": (_htb_lock(_HTB_STALE), "stale-hash comment"),
    "unhashed": (_htb_lock(_HTB_NEW_PURE + "foo==1.0\n"), "not a pin with its hashes"),
    "empty lock": (_htb_lock("# h\n\n"), "not a pin with its hashes"),
    "sdist": (_htb_rep(new_sdist_only=["p==1"]), "new sdist-only"),
    "sdist unread": (_htb_rep(new_sdist_only=None), "new sdist-only"),
    "removed": (_htb_rep(removed_pins=["zeroconf"]), "removed from the lock"),
    "below": (_htb_rep(below_required=["p==1 < 2"]), "below the target's own requirement"),
    "below unread": (_htb_rep(below_required=None), "below the target's own requirement"),
    "budget": ({"budget": _HTB_BUDGET2}, "typing budget disagreement"),
    "stable pin": (_htb_rep(target="2026.12.9"), "stable pin not ok"),
    "mypy": ({"mypy_rc": 1}, "mypy exited"),
    "bundle refused": (_htb_rep(problems=["x"]), "verify-bundle refused"),
    "bundle unread": (_htb_rep(problems=None), "verify-bundle refused"),
    "cooldown": (_htb_rep(cooldown_ok=False), "release-age cooldown"),
    "switch off": ({"automerge_var": "off"}, "HA_TYPING_AUTOMERGE is"),
    "switch ON": ({"automerge_var": "ON"}, "HA_TYPING_AUTOMERGE is"),
    "switch padded": ({"automerge_var": " on"}, "HA_TYPING_AUTOMERGE is"),
}
_htb_unnamed = {}
for _k, (_chg, _needle) in _HTB_REFUSALS.items():
    _why = _htb_va(**_chg)
    if not any(_needle in w for w in _why):
        _htb_unnamed[_k] = _why
R.check("ha_typing_bump verify-automerge passes the one good case and refuses one case per condition, by name",
        _htb_va() == [] and _htb_unnamed == {}, f"good={_htb_va()} unnamed={_htb_unnamed}")


def _htb_vb(new=_HTB_NEW_PURE, *, old=_HTB_OLD, budget=_HTB_BUDGET, target="2026.12.5", routes=None, docker=""):
    routes = {_HA_URL: (200, _pypi_body(80)), _GH_URL: (200, {})} if routes is None else routes
    return _htb.verify_bundle(old, new, "", budget, target, docker_ver=docker, now=_HTB_NOW,
                              opener=_htb_opener(routes))


_HTB_BUNDLE_BAD = {
    "header": (_htb_vb(_HTB_HDR), "header is not main's"),
    "split": (_htb_vb(_HTB_NOBLANK), "no blank line"),
    "stale hash": (_htb_vb(_HTB_STALE), "stale-hash comment"),
    "unhashed": (_htb_vb(_HTB_NEW_PURE + "foo==1.0\n"), "not a pin with its hashes"),
    **{f"form: {k}": (_htb_vb(v), "not a pin with its hashes") for k, v in {
        "option": _HTB_NEW_PURE + "--extra-index-url https://evil.invalid/simple\n",
        "option behind a comment": _HTB_NEW_PURE + "# note \\\n--extra-index-url https://evil.invalid/simple\n",
        "comment": _HTB_NEW_PURE + "# note\n",
        "blank line": _HTB_NEW_PURE + "\n",
        "no newline": _HTB_NEW_PURE[:-1],
        "marker": _HTB_NEW_PURE.replace("mypy==2.4.1", "mypy==2.4.1 ; python_version>'3'"),
        "carriage return": _HTB_NEW_PURE.replace("mypy==2.4.1 \\\n", "mypy==2.4.1 \\\r\n"),
        "option on a pin": _HTB_NEW_PURE[:-1] + " --no-binary=mypy\n",
    }.items()},
    "pinned twice": (_htb_vb(_HTB_NEW_PURE + f"Mypy==2.4.1 \\\n    --hash=sha256:{_HTB_H64}\n"), "pinned twice"),
    "hash of an unchanged pin": (_htb_vb(_HTB_NEW_PURE.replace(f"mypy==2.4.1 \\\n    --hash=sha256:{_HTB_H64}",
                                                               f"mypy==2.4.1 \\\n    --hash=sha256:{_HTB_H64B}")),
                                 "mypy==2.4.1 is unchanged but its lines are not main's"),
    "hash PyPI does not list": (_htb_vb(routes={_HA_URL: (200, _pypi_body(80, digest=_HTB_H64B))}),
                                "are not the digests PyPI lists"),
    "file PyPI lists beside it": (_htb_vb(routes={_HA_URL: (200, {**_pypi_body(80), "urls": [
        *_pypi_body(80)["urls"], *_pypi_body(80, digest=_HTB_H64B)["urls"]]})}), "are not the digests PyPI lists"),
    "budget": (_htb_vb(budget=_HTB_BUDGET2), "budget disagreement"),
    "stable pin": (_htb_vb(target="2026.12.9"), "stable pin not ok"),
    "nothing changed": (_htb_vb(_HTB_OLD, target="2026.12.4"), "no package versions changed"),
    "yanked": (_htb_vb(routes={_HA_URL: (200, {**_pypi_body(80), "info": {"yanked": True, "requires_dist": []}})}), "yanked package"),
}
_htb_vb_unnamed = {k: (rc, r.get("problems")) for k, ((rc, r), needle) in _HTB_BUNDLE_BAD.items()
                   if rc != 1 or not any(needle in p for p in r["problems"])}
_AIO_500 = _htb_vb(_HTB_NEW_TRANS, routes={_HA_URL: (200, _pypi_body(80)), _AIO_URL: (500, {})})
_HA_23 = _htb_vb(routes={_HA_URL: (200, _pypi_body(23))})
_HA_UNTIMED = _htb_vb(routes={_HA_URL: (200, {"info": {"requires_dist": []}, "urls": [
    *_pypi_body(80)["urls"], {"packagetype": "bdist_wheel", "filename": "x-1-py3-none-any.whl"}]})})
_HA_LATE = _htb_vb(routes={_HA_URL: (200, {**_pypi_body(80), "urls": [
    *_pypi_body(80)["urls"], *_pypi_body(0.1)["urls"]]})})
_HA_5H = _htb_vb(docker="2026.12.5", routes={_HA_URL: (200, _pypi_body(5)), _GH_URL: (200, {})})
_HA_UNAGREED = _htb_vb(docker="2026.12.4", routes={_HA_URL: (200, _pypi_body(7)), _GH_URL: (200, {})})


def _htb_g1(add="", requires=(), newpkg=(), third=(), **pins):
    """Problems of a target release naming ``requires``, with ``add`` appended and ``pins`` moved."""
    new = _HTB_NEW_PURE + "".join(f"{n}==1.0.0 \\\n    --hash=sha256:{_HTB_H64}\n" for n in add.split())
    for pin, ver in pins.items():
        new = re.sub(rf"^{pin}==\S+", f"{pin}=={ver}", new, flags=re.M)
    routes = {_HA_URL: (200, _pypi_body(80, requires=requires)), _GH_URL: (200, {}),
              _NEW_URL: (200, _pypi_body(80, requires=newpkg)),
              "https://pypi.org/pypi/third/1.0.0/json": (200, _pypi_body(80, requires=third)),
              **{f"https://pypi.org/pypi/{p}/{v}/json": (200, _pypi_body(80, requires=[])) for p, v in pins.items()}}
    return [p.partition(":")[0] for p in _htb_vb(new, routes=routes)[1]["problems"]]


_HTB_NOBODY, _HTB_DOWN = "nothing that changed requires the added", "moves down and the target does not require it"
_HTB_G1 = {
    "added, named by the target": (_htb_g1("newpkg", ["NewPkg[x]>=1 ; python_version>'3'"]), []),
    "added, named through an added pin": (_htb_g1("newpkg third", ["newpkg==1.0.0"], ["third"]), []),
    "added, named by nothing": (_htb_g1("newpkg", ["newpkg-extra==1"]), [f"{_HTB_NOBODY} newpkg==1.0.0"]),
    "added, the list unread": (_htb_g1("newpkg", None), [f"{_HTB_NOBODY} newpkg==1.0.0"]),
    "added, named by itself": (_htb_g1("newpkg", [], ["newpkg[all]"]), [f"{_HTB_NOBODY} newpkg==1.0.0"]),
    "two added, naming each other": (_htb_g1("newpkg third", [], ["third"], ["newpkg"]),
                                     [f"{_HTB_NOBODY} {n}==1.0.0" for n in ("newpkg", "third")]),
    "up": (_htb_g1(aiohttp="3.14.6"), []),
    "down": (_htb_g1(aiohttp="3.9.0"), [f"aiohttp==3.9.0 is below main's 3.14.5; it {_HTB_DOWN}"]),
    "down, required": (_htb_g1(requires=["aiohttp==3.9.0"], aiohttp="3.9.0"), []),
    "down, another version required": (_htb_g1(requires=["aiohttp==3.9.1"], aiohttp="3.9.0"),
                                       [f"aiohttp==3.9.0 is below main's 3.14.5; it {_HTB_DOWN}"]),
    "down, an extra's version": (_htb_g1(requires=["aiohttp==3.9.0 ; extra == 'all'"], aiohttp="3.9.0"),
                                 [f"aiohttp==3.9.0 is below main's 3.14.5; it {_HTB_DOWN}"]),
    "down, the list unread": (_htb_g1(requires=None, aiohttp="3.9.0"),
                              [f"aiohttp==3.9.0 is below main's 3.14.5; it {_HTB_DOWN}"]),
}
_htb_g1_bad = {k: got for k, (got, want) in _HTB_G1.items() if got != want}
R.check("ha_typing_bump verify-bundle refuses an added pin that no changed pin's requirements lead to, and a pin "
        "that moves down without the target requiring that version",
        _htb_g1_bad == {}, str(_htb_g1_bad))
_htb_back = _htb.verify_bundle(_HTB_NEW_PURE, _HTB_OLD, "", _HTB_BUDGET, "2026.12.4", now=_HTB_NOW, opener=_htb_opener(
    {_HA_URL.replace("12.5", "12.4"): (200, _pypi_body(80, requires=[]))}))
R.check("ha_typing_bump verify-bundle takes an older homeassistant when it is the target itself",
        _htb_back[0] == 0, str(_htb_back[1]["problems"]))
R.check("ha_typing_bump verify-bundle refuses one case per condition, by name, and holds the cooldown at 23h, "
        "5h, an unread release, an untimed file, a file added later and a disagreeing image",
        _htb_vb_unnamed == {}
        and [x[1]["cooldown_ok"] for x in (_AIO_500, _HA_23, _HA_UNTIMED, _HA_5H, _HA_UNAGREED, _HA_LATE)] == [False] * 6,
        f"unnamed={_htb_vb_unnamed} cooldown={[x[1]['cooldown_ok'] for x in (_AIO_500, _HA_23, _HA_UNTIMED, _HA_5H, _HA_UNAGREED, _HA_LATE)]}")

_AIO_OLD_URL = "https://pypi.org/pypi/aiohttp/3.14.5/json"


def _htb_sdist(old_route):
    return _htb_vb(_HTB_NEW_TRANS, routes={
        _HA_URL: (200, _pypi_body(80)), _AIO_URL: (200, _pypi_body(80, wheel=False)),
        **old_route})[1]["new_sdist_only"]


_sd_had = _htb_sdist({_AIO_OLD_URL: (200, _pypi_body(900))})
_sd_never = _htb_sdist({_AIO_OLD_URL: (200, _pypi_body(900, wheel=False))})
_sd_unread = _htb_sdist({})
R.check("ha_typing_bump names a package whose wheel is gone, and not one that never had a wheel",
        (_sd_had, _sd_never) == (["aiohttp==3.14.6"], []), f"had={_sd_had} never={_sd_never}")
R.check("ha_typing_bump names a source-only package whose old release is unread",
        _sd_unread == ["aiohttp==3.14.6"], str(_sd_unread))


def _htb_ready(code=200, filename="x-1-py3-none-any.whl", yanked=False):
    return _htb.check_release(_HTB_OLD, "2026.12.5", opener=_htb_opener({_HA_URL: (code, {
        "info": {"yanked": yanked}, "urls": [{"packagetype": "bdist_wheel", "filename": filename}]})}))[0]


_rd_got = [_htb_ready(filename=f"x-1-{t}.whl") for t in
           ("py3-none-any", "cp314-cp314-manylinux_2_28_x86_64", "cp313-cp313-manylinux_2_28_x86_64", "cp313-cp313-win_amd64")]
R.check("ha_typing_bump waits for a release that has a file for this Python",
        _rd_got == ["ready", "ready", "waiting-pypi", "waiting-pypi"], str(_rd_got))
_rd_other = [_htb_ready(code=203), _htb_ready(yanked=True)]
R.check("ha_typing_bump waits for a release that answers 200 and is not yanked",
        _rd_other == ["waiting-pypi"] * 2, str(_rd_other))

# The compile step resolves without running anything but main's own source-only pins
with _tempfile.TemporaryDirectory() as _uv_td:
    _uv = Path(_uv_td) / "uv"
    _uv.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$0.args"\nfor a in "$@"; do out=$a; done\ncp "$0.body" "$out"\n',
                   encoding="utf-8")
    _uv.chmod(0o755)
    Path(f"{_uv}.body").write_text(_htb.split_lock(_HTB_NEW_PURE)[1], encoding="utf-8")
    for _n, _t in (("lock", _HTB_OLD), ("budget", json.dumps(_HTB_BUDGET))):
        (Path(_uv_td) / _n).write_text(_t, encoding="utf-8")
    _uv_new = _htb.compile_lock(
        Path(_uv_td) / "lock", Path(_uv_td) / "budget", "2026.12.5", str(_uv), Path(_uv_td) / "out",
        opener=_htb_opener({
            f"https://pypi.org/pypi/{n}/{v}/json": (200, _pypi_body(900, wheel=n != "aiohttp"))
            for n, v in (("aiohttp", "3.14.5"), ("mypy", "2.4.1"))}))
    _uv_args = Path(f"{_uv}.args").read_text(encoding="utf-8").splitlines()
_uv_opts = [_uv_args[i:i + 2] for i, a in enumerate(_uv_args)
            if a in ("--only-binary", "--no-binary", "--build-constraints", "--require-build-hashes")]
R.check("ha_typing_bump compile lets uv build main's source-only pins alone, with the hashed build tools",
        _uv_new == _HTB_NEW_PURE and [o[0] for o in _uv_opts] == ["--only-binary", "--build-constraints",
                                                                "--require-build-hashes", "--no-binary"]
        and _uv_opts[0][1] == ":all:" and _uv_opts[1][1].endswith("tests/requirements-build.txt")
        and _uv_opts[3][1] == "aiohttp", str(_uv_opts))

# N4: pins older than the target's own exact requirement, and pins that vanish
_HTB_REQ = ["aiohttp==3.14.7", "mypy[x] == 2.4.1", "mypy==9 ; extra == \"all\"", "homeassistant-stubs>=1"]
_n4_below = _htb_vb(routes={_HA_URL: (200, _pypi_body(80, requires=_HTB_REQ))})[1]["below_required"]
_n4_unread = _htb_vb(routes={_HA_URL: (200, _pypi_body(80, requires=None))})[1]["below_required"]
_n4_gone = _htb_vb(old=_HTB_OLD + f"zeroconf==1.0 \\\n    --hash=sha256:{_HTB_H64}\n")[1]["removed_pins"]
_n4_order = [_htb._is_below(p, q) for p, q in
             (("1.2", "1.2"), ("1.3", "1.2.9"), ("2.11.0", "2.11.1"), ("1.0", "1.0rc1"),
              ("1.0rc1", "1.0"), ("x", "1.0"), ("1.2.0", "1.2"))]
R.check("ha_typing_bump lists a pin below the target's exact requirement and a removed pin, unread as unread",
        _n4_below == ["aiohttp==3.14.5 < 3.14.7"] and _n4_unread is None and _n4_gone == ["zeroconf"]
        and _n4_order == [False, False, True, False, True, True, False],
        f"below={_n4_below} unread={_n4_unread} removed={_n4_gone} order={_n4_order}")

_HTB_PP = {
    "stale hash": ("# aiohttp==1\n\n" + _HTB_OLD.split("\n\n", 1)[1], _PP_NO_M, _HTB_BUDGET, "2026.12.5", "stale-hash comment"),
    "unhashed": (_HTB_OLD, _PP_NO_M + "foo==1.0\n", _HTB_BUDGET, "2026.12.5", "not a pin with its hashes"),
    "budget": (_HTB_OLD, _PP_NO_M, _HTB_BUDGET2, "2026.12.5", "budget disagreement"),
    "stable pin": (_HTB_OLD, _PP_NO_M, _HTB_BUDGET, "2026.12.9", "stable pin not ok"),
}
_htb_pp_unnamed = {}
for _k, (_o, _b, _bud, _t, _needle) in _HTB_PP.items():
    try:
        _htb.postprocess_lock(_o, _b, _bud, _t)
        _htb_pp_unnamed[_k] = "passed"
    except ValueError as _e:
        if _needle not in str(_e):
            _htb_pp_unnamed[_k] = str(_e)
R.check("ha_typing_bump compile refuses one case per lock invariant, by name", _htb_pp_unnamed == {},
        str(_htb_pp_unnamed))

_pp_late = _htb.postprocess_lock(
    _HTB_OLD, _PP_NO_M.replace(_HTB_H64, f"{_HTB_H64B} \\\n    --hash=sha256:{_HTB_H64}"), _HTB_BUDGET, "2026.12.5")
_pp_moved = {k for k, v in _htb.lock_stanzas(_pp_late).items() if _HTB_H64B in v[1]}
R.check("ha_typing_bump compile keeps main's lines for a pin whose version stays, whatever PyPI lists now",
        _pp_moved == {"homeassistant", "orjson"}, str(_pp_moved))

# F1: nothing is armed; approval and merge happen at a head read in this run
_HTB_APPROVAL = {"id": 7, "state": "APPROVED", "commit_id": _HTB_HEAD, "user": {"login": "hpo-approver[bot]"}}
_HTB_GATE = {"name": "gate", "head_sha": _HTB_HEAD, "app": {"slug": "github-actions"},
             "status": "completed", "conclusion": "success", "id": 2}
_HTB_GATE_CASES = {
    "green": ([_HTB_GATE], True),
    "none": ([], False),
    "other name": ([{**_HTB_GATE, "name": "typing"}], False),
    "other head": ([{**_HTB_GATE, "head_sha": "2" * 40}], False),
    "other app": ([{**_HTB_GATE, "app": {"slug": "x"}}], False),
    "newer red": ([_HTB_GATE, {**_HTB_GATE, "id": 3, "conclusion": "failure"}], False),
    "newer running": ([{**_HTB_GATE, "id": 3, "status": "in_progress"}, _HTB_GATE], False),
}
_htb_gate_bad = [k for k, (runs, want) in _HTB_GATE_CASES.items() if _htb.gate_green(runs, _HTB_HEAD) is not want]
R.check("ha_typing_bump takes gate as green only from the newest Actions run of that name at the head",
        _htb_gate_bad == [], str(_htb_gate_bad))


def _htb_land(*, why=(), reviews=(), gate=(_HTB_GATE,), approver=True, codes=None, unread=""):
    """land against a GitHub that keeps its reviews: (rc, lines, writes, approvals left)."""
    calls, codes, state = [], codes or {}, [dict(r) for r in reviews]

    def call(method, path, header, body=None):
        tail, _, query = path.split(f"repos/{_HTB_REPO}/", 1)[1].partition("?")
        if method != "GET":
            calls.append((method, tail, header, (body or {}).get("sha") or (body or {}).get("commit_id")))
            code = codes.get(tail.rsplit("/", 1)[1], 200)
            if code == 200 and method == "POST":
                state.append({**_HTB_APPROVAL, "id": 8, "commit_id": body["commit_id"]})
            if code == 200 and tail.endswith("dismissals"):
                next(r for r in state if str(r["id"]) == tail.split("/")[3])["state"] = "DISMISSED"
            return code, {}
        if unread and tail.endswith(unread):
            return 502, None
        if tail.endswith("check-runs"):
            return 200, {"check_runs": list(gate)}
        if tail.endswith("reviews"):
            page = int(re.search(r"\bpage=(\d+)", query)[1])
            return 200, state[100 * (page - 1):100 * page]
        return 200, [{"number": 9}] if tail == "pulls" else []

    headers = {"author": "A", "approver": "B" if approver else None, "checks": "C"}
    rc, lines = _htb.land(9, _HTB_HEAD, _HTB_REPO, headers, lambda *_a: list(why), call=call)
    return rc, lines, calls, _htb.standing_approvals(state)


_HTB_POST = ("POST", "pulls/9/reviews", "B", _HTB_HEAD)
_HTB_PUT = ("PUT", "pulls/9/merge", "A", _HTB_HEAD)
_HTB_DISMISS = ("PUT", "pulls/9/reviews/7/dismissals", "A", None)
_HTB_BACK = ("PUT", "pulls/9/reviews/8/dismissals", "A", None)
_HTB_OLDER = {**_HTB_APPROVAL, "commit_id": "2" * 40}
_HTB_LAND = {
    "green": (_htb_land(), 0, [_HTB_POST, _HTB_PUT], "merged", [8]),
    "approved already": (_htb_land(reviews=[_HTB_APPROVAL]), 0, [_HTB_DISMISS, _HTB_POST, _HTB_PUT], "merged", [8]),
    "gate pending": (_htb_land(gate=(), reviews=[_HTB_APPROVAL]), 0, [_HTB_DISMISS], "pending: gate is not green", []),
    "refused": (_htb_land(why=["HA_TYPING_AUTOMERGE is 'off', not 'on'"], reviews=[_HTB_APPROVAL]), 0,
                [_HTB_DISMISS], "REFUSED: HA_TYPING_AUTOMERGE", []),
    "refused, older approval": (_htb_land(why=["x"], reviews=[_HTB_OLDER]), 0, [_HTB_DISMISS], "REFUSED", []),
    "refused, none standing": (_htb_land(why=["x"], reviews=[{**_HTB_APPROVAL, "state": "DISMISSED"}]), 0,
                               [], "REFUSED", []),
    "refused, approval on the second page": (
        _htb_land(why=["x"], reviews=[{"id": 100 + i} for i in range(100)] + [_HTB_APPROVAL]), 0,
        [_HTB_DISMISS], "REFUSED", []),
    "no approver": (_htb_land(approver=False), 3, [], "ready", []),
    "no approver, gate pending": (_htb_land(approver=False, gate=()), 0, [], "pending", []),
    "approval refused": (_htb_land(codes={"reviews": 403}), 1, [_HTB_POST], "approval refused", []),
    "dismissal refused": (_htb_land(why=["x"], reviews=[_HTB_APPROVAL], codes={"dismissals": 403}), 2,
                          [_HTB_DISMISS], "dismissal of review 7", [7]),
    "rule not met": (_htb_land(codes={"merge": 405}), 0, [_HTB_POST, _HTB_PUT, _HTB_BACK], "::warning", []),
    "head moved": (_htb_land(codes={"merge": 409}), 0, [_HTB_POST, _HTB_PUT, _HTB_BACK], "::warning", []),
    "merge refused": (_htb_land(codes={"merge": 500}), 1, [_HTB_POST, _HTB_PUT, _HTB_BACK], "merge refused", []),
    "reviews unread": (_htb_land(unread="reviews"), 2, [], "unread", []),
    "checks unread": (_htb_land(unread="check-runs"), 2, [], "unread", []),
}
_htb_land_bad = {k: got for k, (got, rc, calls, needle, left) in _HTB_LAND.items()
                 if got[0] != rc or got[2] != calls or got[3] != left or not any(needle in ln for ln in got[1])}
R.check("ha_typing_bump land approves only with gate green, merges that head pinned by sha, and leaves no "
        "approval on any other answer",
        _htb_land_bad == {}, str(_htb_land_bad))

_da = lambda pr, have, rc: _htb.decide_pr_action(pr, have, "2026.12.5", rc)
_da_got = [
    _da(None, "", 0), _da(None, "", 1),
    _da(_HTB_PR, "2026.12.5", 0),
    _da({**_HTB_PR, "auto_merge": {"merge_method": "MERGE"}}, "2026.12.5", 0),
    _da(_htb_pr(draft=True), "2026.12.5", 1),
    _da(_htb_pr(draft=True), "2026.12.5", 0),
    _da(_HTB_PR, "2026.12.5", 1),
    _da(_HTB_PR, "2026.12.4", 0),
    _da(_htb_pr(mergeable=False), "2026.12.5", 0),
]
R.check("ha_typing_bump decide-pr-action reads an open ready pull request's conditions on every run",
        _da_got == ["open-ready", "open-draft", "land", "land", "already-open",
                    "update-ready", "update-draft", "update-ready", "update-ready"],
        str(_da_got))

# F2: only the bot's own one lock commit is overwritten
_HTB_BOT = "331381602+hpo-author[bot]@users.noreply.github.com"


def _htb_git(cwd, *args, author=_HTB_BOT, committer=_HTB_BOT):
    env = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_COMMITTER_NAME": "c",
           "GIT_AUTHOR_EMAIL": author, "GIT_COMMITTER_EMAIL": committer,
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout


def _htb_commit(cwd, path, text, **who):
    f = Path(cwd) / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")
    _htb_git(cwd, "add", "-A", **who)
    _htb_git(cwd, "commit", "-qm", "c", **who)


_htb_branch = {}
with _tempfile.TemporaryDirectory() as _htb_td:
    _htb_git(_htb_td, "init", "-q", "-b", "main")
    _htb_commit(_htb_td, "tests/requirements-typing.txt", "a\n")
    for _name, _commits in (
        ("merged", []),
        ("bot", [("tests/requirements-typing.txt", {})]),
        ("two", [("tests/requirements-typing.txt", {}), ("x.py", {})]),
        ("author", [("tests/requirements-typing.txt", {"author": "s@x"})]),
        ("committer", [("tests/requirements-typing.txt", {"committer": "s@x"})]),
        ("other file", [("x.py", {})]),
    ):
        _htb_git(_htb_td, "checkout", "-q", "-B", "b", "main")
        for _i, (_p, _who) in enumerate(_commits):
            _htb_commit(_htb_td, _p, f"{_name}{_i}\n", **_who)
        _htb_branch[_name] = _htb.branch_refusals(Path(_htb_td), "main", "b")
    _htb_branch["unread"] = _htb.branch_refusals(Path(_htb_td), "main", "nosuch")
_HTB_BRANCH_WANT = {"merged": "", "bot": "", "two": "commits ahead", "author": "commit author is",
                    "committer": "committer is", "other file": "does not touch the lock alone",
                    "unread": "branch unread"}
R.check("ha_typing_bump verify-branch refuses a standing branch holding more than one App commit of the lock alone",
        all((not _htb_branch[k]) if not w else any(w in line for line in _htb_branch[k])
            for k, w in _HTB_BRANCH_WANT.items()), str(_htb_branch))

# F3: bus.sh exempts only while the approver App's approval stands at the head
_BUS_TXT = (Path(__file__).resolve().parents[1] / "tools" / "audit" / "seat" / "bus.sh").read_text(encoding="utf-8")
_BUS_FN = _BUS_TXT[_BUS_TXT.index("ha_typing_bump_exempt() {"):]
_BUS_FN = _BUS_FN[:_BUS_FN.index("\n}\n") + 3]


def _htb_exempt(reviews) -> int:
    with _tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        (tdp / "pr.json").write_text(json.dumps({**_HTB_PR, "changed_files": 1}), encoding="utf-8")
        (tdp / "files.json").write_text(json.dumps(_HTB_FILES), encoding="utf-8")
        (tdp / "reviews.json").write_text(json.dumps(reviews), encoding="utf-8")
        (tdp / "gh").write_text(
            '#!/bin/sh\ncase "$2" in *reviews*) cat "$D/reviews.json" ;; *files*) cat "$D/files.json" ;; '
            '*) cat "$D/pr.json" ;; esac\n', encoding="utf-8")
        (tdp / "gh").chmod(0o755)
        return subprocess.run(
            _GHA_RUN + [_BUS_FN + f"ha_typing_bump_exempt 9999 {_HTB_HEAD}"],
            env={**os.environ, "D": td, "HPO_BUS_GH": str(tdp / "gh"), "REPO": _HTB_REPO,
                 "ROOT": str(Path(__file__).resolve().parents[1])},
            capture_output=True, text=True).returncode


_bus_got = [_htb_exempt(r) for r in (
    [_HTB_APPROVAL], [], [{**_HTB_APPROVAL, "state": "DISMISSED"}],
    [{**_HTB_APPROVAL, "commit_id": "2" * 40}], [{**_HTB_APPROVAL, "user": {"login": "other"}}])]
R.check("bus.sh sends a reviewer to a ha-typing-bump pull request unless the approver's approval stands at its head",
        _bus_got == [0, 1, 1, 1, 1] and 'ha_typing_bump_exempt "$pr" "$h"' in _BUS_TXT, str(_bus_got))

# N1, N5 and F2: the publish step itself, run with stand-in commands
_HTB_RUN = _HTB_WF_DOC["jobs"]["publish"]["steps"][-1]["run"]
_HTB_REAL = Path(__file__).resolve().parents[1] / "tools" / "ci" / "ha_typing_bump.py"
_HTB_STUB_TOOL = '''import os, sys
cmd = sys.argv[1]
log = open(os.environ["LOG"], "a")
log.write(cmd + "\\n")
log.close()
if cmd == "verify-branch":
    os.execv(sys.executable, [sys.executable, "-I", os.environ["REAL"], *sys.argv[1:]])
if cmd == "verify-bundle":
    open(sys.argv[sys.argv.index("--report-out") + 1], "w").write("{}")
if cmd == "decide-pr-action":
    print(os.environ["FAKE_ACTION"])
if cmd in ("print-title", "print-body"):
    print("t")
if cmd == "land" and "--approver-header" not in sys.argv:
    sys.exit(int(os.environ["LAND_RC"]))
if cmd == "withdraw":
    sys.exit(int(os.environ["LAND_RC"]))
'''
_HTB_STUB_MINT = '''mint_identity() { WHO=${MINT_ID:-hpo-author}; }
mint_token() { echo "mint $WHO $2" >> "$LOG"; PRIV=$(mktemp -d "$RUNNER_TEMP/mint.XXXXXX"); echo "Authorization: Bearer tok" > "$PRIV/token.h"; }
mint_cleanup() { :; }
'''
_HTB_STUB_CURL = '''#!/bin/sh
for a in "$@"; do case "$a" in http*) url=$a ;; esac; done
echo "curl $url" >> "$LOG"
case "$url" in
  *"pulls?head="*) [ -z "$FAIL_LIST" ] || exit 22; if [ -n "$OPEN_HEAD" ]; then echo '[{"number": 5}]'; else echo "[]"; fi ;;
  */pulls/5) echo "{\\"head\\": {\\"sha\\": \\"$OPEN_HEAD\\"}}" ;;
  *) echo '{"number": 5}' ;;
esac
'''


def _htb_publish(action="open-ready", *, run=None, land_rc=0, approver="p", fail_list="", refuse_push=False, move_main=False, seat_commit=False, open_pr=False, lock="new\n"):
    with _tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        src, origin, work, tmp, bin_ = (tdp / n for n in ("src", "origin.git", "work", "tmp", "bin"))
        for d in (src, tmp, bin_, tmp / "bundle"):
            d.mkdir(parents=True, exist_ok=True)
        _htb_git(src, "init", "-q", "-b", "main")
        (src / "tools" / "pr").mkdir(parents=True)
        (src / "tools" / "ci").mkdir(parents=True)
        (src / "tools" / "pr" / "app_mint.sh").write_text(_HTB_STUB_MINT, encoding="utf-8")
        (src / "tools" / "ci" / "ha_typing_bump.py").write_text(_HTB_STUB_TOOL, encoding="utf-8")
        (src / "tests").mkdir()
        (src / "tests" / "typing_ruler.py").write_text(
            "def lock_pins(text):\n    return {}\n", encoding="utf-8")
        _htb_commit(src, "tests/requirements-typing.txt", "old\n")
        _htb_git(tdp, "clone", "-q", "--bare", str(src), str(origin))
        if seat_commit:
            _htb_git(src, "checkout", "-q", "-b", "chore/ha-typing-bump")
            _htb_commit(src, "x.py", "seat\n", author="s@x", committer="s@x")
            _htb_git(src, "push", "-q", str(origin), "chore/ha-typing-bump")
            _htb_git(src, "checkout", "-q", "main")
        open_head = ""
        if open_pr:
            _htb_git(src, "checkout", "-q", "-b", "chore/ha-typing-bump")
            _htb_commit(src, "tests/requirements-typing.txt", "new\n")
            _htb_git(src, "push", "-q", str(origin), "chore/ha-typing-bump")
            open_head = _htb_git(src, "rev-parse", "HEAD").strip()
            _htb_git(src, "checkout", "-q", "main")
        _htb_git(tdp, "clone", "-q", str(origin), str(work))
        (tmp / "bundle" / "requirements-typing.txt").write_text(lock, encoding="utf-8")
        if move_main:
            _htb_commit(src, "tests/requirements-typing.txt", "moved\n")
            _htb_git(src, "push", "-q", str(origin), "main")
        if refuse_push:
            hook = origin / "hooks" / "pre-receive"
            hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            hook.chmod(0o755)
        (bin_ / "curl").write_text(_HTB_STUB_CURL, encoding="utf-8")
        (bin_ / "gh").write_text('#!/bin/sh\necho "gh $*" >> "$LOG"\n', encoding="utf-8")
        for n in ("curl", "gh"):
            (bin_ / n).chmod(0o755)
        log = tdp / "log"
        log.write_text("", encoding="utf-8")
        before = _htb_git(origin, "for-each-ref", "refs/heads/chore/")
        proc = subprocess.run(
            _GHA_RUN + [run or _HTB_RUN], cwd=work, capture_output=True, text=True,
            env={**os.environ, "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}", "RUNNER_TEMP": str(tmp),
                 "LOG": str(log), "REAL": str(_HTB_REAL), "FAKE_ACTION": action, "FAIL_LIST": fail_list,
                 "REPO": _HTB_REPO, "OWNER": "tvofi", "TARGET": "2026.12.5", "DOCKER_VER": "2026.12.5",
                 "BASE_LOCK_SHA256": _htb.sha256_text("old\n"), "LOCK_SHA256": _htb.sha256_text("new\n"),
                 "RUN_URL": "u", "MYPY_RC": "0", "AUTOMERGE_VAR": "off", "OPEN_HEAD": open_head, "AUTHOR_PEM": "p", "AUTHOR_APPID": "1",
                 "APPROVER_PEM": approver, "APPROVER_APPID": "2", "LAND_RC": str(land_rc), "CHECKS_TOKEN": "c",
                 "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull})
        pushed = _htb_git(origin, "for-each-ref", "refs/heads/chore/") != before
        lines = log.read_text(encoding="utf-8").splitlines()
        return (proc.returncode != 0, pushed, "land" in lines,
                [ln for ln in lines if ln.split()[0] in ("mint", "land", "withdraw")], proc.stdout[-300:])


_HTB_PUB = {
    "good": (_htb_publish(), (False, True, True)),
    "open pull request": (_htb_publish("land", open_pr=True), (False, False, True)),
    "a lock prepare did not seal": (_htb_publish(lock="other\n"), (True, False, False)),
    "unread list": (_htb_publish(fail_list="1"), (True, False, False)),
    "no action": (_htb_publish(""), (True, False, False)),
    "unknown action": (_htb_publish("arm-only"), (True, False, False)),
    "refused push": (_htb_publish("open-draft", refuse_push=True), (True, False, False)),
    "main moved": (_htb_publish(move_main=True), (False, False, False)),
    "seat commit": (_htb_publish("update-ready", seat_commit=True), (False, False, False)),
}
_htb_pub_bad = {k: got for k, (got, want) in _HTB_PUB.items() if got[:3] != want}
R.check("ha-typing-bump.yml's publish step stops at a failed step, pushes nothing over a moved lock or a "
        "seat's commit, and lands the head it pushed",
        _htb_pub_bad == {}, str(_htb_pub_bad))

_HTB_MINT_A = 'mint hpo-author {"contents":"write","pull_requests":"write"}'
_HTB_MINT_B = 'mint hpo-approver {"pull_requests":"write"}'
_HTB_WD_RUN = _HTB_WF_DOC["jobs"]["withdraw"]["steps"][-1]["run"]
_HTB_WD = ['mint hpo-author {"pull_requests":"write"}', "withdraw"]
_HTB_MINTS = {
    "not ready": (_htb_publish(), False, [_HTB_MINT_A, "land"]),
    "ready": (_htb_publish(land_rc=3), False, [_HTB_MINT_A, "land", _HTB_MINT_B, "land"]),
    "ready, open pull request": (_htb_publish("land", open_pr=True, land_rc=3), False,
                                 [_HTB_MINT_A, "land", _HTB_MINT_B, "land"]),
    "ready, no approver": (_htb_publish(land_rc=3, approver=""), False, [_HTB_MINT_A, "land"]),
    "land failed": (_htb_publish(land_rc=2), True, [_HTB_MINT_A, "land"]),
    "withdraw": (_htb_publish(run=_HTB_WD_RUN), False, _HTB_WD),
    "withdraw failed": (_htb_publish(run=_HTB_WD_RUN, land_rc=2), True, _HTB_WD),
}
_htb_mints_bad = {k: got for k, (got, red, want) in _HTB_MINTS.items() if (got[0], got[3]) != (red, want)}
R.check("ha-typing-bump.yml mints the approver's token only once land is ready, each token narrowed, and "
        "fails when an approval is not withdrawn",
        _htb_mints_bad == {}, str(_htb_mints_bad))

_htb_wd_calls = []


def _htb_wd_call(method, path, header, body=None):
    if method != "GET":
        _htb_wd_calls.append((method, path))
        return 200, {}
    return 200, [{"number": 5}] if "/pulls?" in path else [_HTB_APPROVAL]


_htb_wd_nums = _htb.withdraw_open(_HTB_REPO, "A", call=_htb_wd_call)
R.check("ha_typing_bump withdraw dismisses the standing approval of every open bump pull request",
        (_htb_wd_nums, _htb_wd_calls) == ([5], [("PUT", f"repos/{_HTB_REPO}/pulls/5/reviews/7/dismissals")]),
        f"{_htb_wd_nums} {_htb_wd_calls}")

with _tempfile.TemporaryDirectory() as _htb_td:
    (Path(_htb_td) / "curl").write_text(
        '#!/bin/sh\nfor a in "$@"; do last=$a; done\ncase "$last" in *access_tokens) '
        'printf "%s\\n" "$@" > "$D/args"; echo \'{"token": "t"}\' ;; *) echo \'{"id": 9}\' ;; esac\n', encoding="utf-8")
    (Path(_htb_td) / "openssl").write_text("#!/bin/sh\ncat > /dev/null\nprintf x\n", encoding="utf-8")
    for _n in ("curl", "openssl"):
        (Path(_htb_td) / _n).chmod(0o755)

    def _htb_mint_args(arg: str) -> list[str]:
        subprocess.run(
            _GHA_RUN + [f"die() {{ exit 1; }}; API=u ACCEPT=a MINT_APPID=1 MINT_KEY=k; . tools/pr/app_mint.sh; "
                        f"mint_token o/r {arg}; rm \"$PRIV/token.h\""],
            cwd=Path(__file__).resolve().parents[1], check=True,
            env={**os.environ, "PATH": f"{_htb_td}{os.pathsep}{os.environ['PATH']}", "D": _htb_td, "TMPDIR": _htb_td})
        return [a for a in (Path(_htb_td) / "args").read_text(encoding="utf-8").splitlines() if "permissions" in a]

    _htb_mint_got = [_htb_mint_args(a) for a in ("""'{"pull_requests":"write"}'""", "")]
R.check("app_mint.sh asks for the permissions it is given, and for the App's whole grant without them",
        _htb_mint_got == [['{"permissions":{"pull_requests":"write"}}'], []], str(_htb_mint_got))

print('checks',R.n,'failed',len(R.bad)); [print('  RED',x[:110]) for x in R.bad]; sys.exit(bool(R.bad))
