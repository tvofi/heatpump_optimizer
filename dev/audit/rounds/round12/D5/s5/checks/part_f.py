"""D5-s5 checks, part f: units 87-172 of tools/audit/seat/bus.sh, in units.tsv order.

Every check drives bus.sh (its subcommands, its functions, or its self-test stubs) against a temporary
bare origin, with `gh`, the poster, the classifier and the packet renderer stubbed.
"""
import atexit, functools, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *

BUS = ROOT / "tools/audit/seat/bus.sh"
SRC = BUS.read_text(encoding="utf-8")


@functools.lru_cache(maxsize=None)
def W():
    d = Path(tempfile.mkdtemp(prefix="d5f-"))
    atexit.register(shutil.rmtree, d, True)
    return d


def stub_text(name):
    return re.search(r'cat > "\$W/%s" <<\'P\'\n(.*?)\nP\n' % name, SRC, re.S).group(1) + "\n"


@functools.lru_cache(maxsize=None)
def base_env():
    w = W()
    for n in ("bin", "home", "tmp", "hposd", "ap", "fx", "noid"):
        (w / n).mkdir(exist_ok=True)
    (w / "bin/gh").write_text("#!/bin/sh\necho \"$*\" >> \"$D5_GH_LOG\"\n[ -n \"${BUS_LIVE:-}\" ] && { echo \"$BUS_LIVE\"; exit 0; }\nexit 1\n")
    (w / "bin/gh").chmod(0o755)
    for n in ("poster", "packer", "classifier", "inherited", "posted"):
        (w / n).write_text(stub_text(n))
    (w / "poster").chmod(0o755)
    for n in ("ap", "fx"):
        subprocess.run(["openssl", "genrsa", "-out", str(w / n / "identity-approver.pem"), "2048"], capture_output=True, check=True)
    e = {k: v for k, v in os.environ.items() if not k.startswith(("HPO_", "BUS_", "GIT_", "PR_", "GH_", "GITHUB_"))}
    e.update(PATH=f"{w}/bin:{e['PATH']}", HOME=str(w / "home"), TMPDIR=str(w / "tmp"), HPO_STATE_DIR=str(w / "hposd"),
             HPO_BUS_POSTER=str(w / "poster"), HPO_BUS_REPO="o/r", HPO_BUS_PACKER=f"bash {w}/packer",
             HPO_CLASSIFY=f"bash {w}/classifier", HPO_BUS_INHERITED=f"bash {w}/inherited",
             HPO_BUS_POSTED=f"bash {w}/posted", HPO_IDENTITY_DIR=str(w / "ap"), HPO_BUS_CHECKS="printf {\"check_runs\":[]}",
             BUS_TEST_CALLS=str(w / "calls"), BUS_TEST_LAST=str(w / "last"), BUS_TEST_PACKS=str(w / "packs"),
             BUS_TEST_CLASSIFIES=str(w / "classifies"), D5_GH_LOG=str(w / "ghlog"), HPO_BUS_READ_SLEEP="0",
             GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
             GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    for n in ("calls", "packs", "classifies", "ghlog"):
        (w / n).touch()
    return e


class Repo:
    """A bare origin, a seat clone and one bus state directory."""
    n = 0

    def __init__(self):
        Repo.n += 1
        base_env()
        self.d = W() / f"r{Repo.n}"
        self.o, self.seat, self.state = self.d / "origin.git", self.d / "seat", self.d / "state"
        self.state.mkdir(parents=True)
        self.sh(f"git init -q --bare -b main {self.o} && git init -q -b main {self.seat}", cwd=self.d)
        self.git("remote", "add", "origin", str(self.o))
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.base = self.head()
        self.git("push", "-q", "origin", "HEAD:refs/heads/main")
        self.git("fetch", "-q", "origin")
        self.h1 = self.commit("h1.txt")

    def env(self, **kw):
        e = dict(base_env(), HPO_BUS_STATE=str(self.state), HPO_BUS_LEDGER=str(self.d / "ledger/cloud-relay.log"))
        e.update({k: str(v) for k, v in kw.items()})
        return e

    def sh(self, script, cwd=None, **kw):
        p = subprocess.run(["bash", "-c", script], cwd=cwd or self.seat, env=self.env(**kw), capture_output=True, text=True, timeout=60)
        return p.returncode, p.stdout + p.stderr

    def git(self, *a):
        p = subprocess.run(["git", *a], cwd=self.seat, env=self.env(), capture_output=True, text=True, check=True)
        return p.stdout.strip()

    def head(self):
        return self.git("rev-parse", "HEAD")

    def commit(self, name, msg=None):
        (self.seat / name).parent.mkdir(parents=True, exist_ok=True)
        (self.seat / name).write_text(name + "\n")
        self.git("add", name)
        self.git("commit", "-q", "-m", msg or name)
        return self.head()

    def bus(self, *a, **kw):
        p = subprocess.run(["bash", str(BUS), *a], cwd=self.seat, env=self.env(**kw), capture_output=True, text=True, timeout=60)
        return p.returncode, p.stdout + p.stderr

    def ref(self, name):
        p = subprocess.run(["git", "--git-dir", str(self.o), "rev-parse", "--verify", "-q", name], capture_output=True, text=True)
        return p.stdout.strip()

    def reg(self):
        f = self.state / "dispatched"
        return f.read_text().splitlines() if f.exists() else []

    def nonce(self, out):
        m = re.search(r"^bus-nonce: ([0-9a-f]{32})$", out, re.M)
        return m.group(1) if m else ""

    def publish(self, sha):
        """Make <sha> a branch tip on origin, as a pull request's head is."""
        self.git("push", "-q", "-f", "origin", f"{sha}:refs/heads/t/{sha[:12]}")
        return sha

    def verdict_ref(self, pr, word, sha):
        """One more commit on verdict/<pr> whose subject names the verdict."""
        p = self.ref(f"refs/heads/verdict/{pr}")
        if p:
            self.git("fetch", "-q", "origin", f"verdict/{pr}")
        t = self.git("commit-tree", self.git("rev-parse", "HEAD^{tree}"), *(["-p", p] if p else []), "-m",
                     f"verdict: #{pr} Fix review: {word} {sha}")
        self.git("push", "-q", "origin", f"{t}:refs/heads/verdict/{pr}")

    def propose(self, pr, head, word="merge", model=None):
        rc, out = self.bus("dispatch", str(pr), head, "cmsg_R", *(["--model", model] if model else []))
        n = self.nonce(out)
        ev = self.d / f"ev{n[:6]}"
        ev.mkdir()
        (ev / "run.log").write_text(f"measured at {head}\n")
        tail = "" if word == "merge" else " harness: x"
        (self.d / "v.md").write_text(f"Fix review: {word} {head}{tail}\n\nbus-nonce: {n}\n")
        rc, out = self.bus("push-verdict", str(pr), str(self.d / "v.md"), str(ev))
        assert rc == 0, out
        return self.ref(f"refs/heads/review/{pr}")


def funcs(*names):
    """A sourceable copy of bus.sh's definitions (everything above its subcommand switch)."""
    f = W() / "busfuncs.sh"
    if not f.exists():
        body = SRC[:SRC.index("\ncase ${1:-} in\n  push-verdict)")]
        f.write_text(body.replace('ROOT=$(cd "$(dirname -- "$0")/../../.." && pwd)', f"ROOT={ROOT}"))
    return f". {f}; "


def classifies():
    return (W() / "classifies").read_text().splitlines()


def gh_log():
    return (W() / "ghlog").read_text().splitlines()


# ------------------------------------------------------------------ check-runs, registry, dispatch
def c_paginate():
    r = Repo()
    w = r.d
    (w / "two").write_text('{"check_runs":[{"name":"mutation-autofix","status":"queued"}]}\n{"check_runs":[{"name":"claims-autofix","status":"in_progress"}]}\n')
    (w / "gh").write_text(f'echo "$*" >> {w}/args; cat {w}/two\n')
    rc, out = r.sh(funcs() + "autofix_inflight x", HPO_BUS_CHECKS="", HPO_BUS_GH=f"bash {w}/gh")
    pag = "--paginate" in (w / "args").read_text()
    res = {}
    for name, err in (("perm", "gh: Not Found (HTTP 404)"), ("trans", "gh: Server Error (HTTP 502)")):
        (w / name).write_text(f'echo x >> {w}/{name}.n; echo "{err}" >&2; exit 1\n')
        rc2, _ = r.sh(funcs() + "autofix_inflight x", HPO_BUS_CHECKS=f"bash {w}/{name}")
        res[name] = (rc2, len((w / f"{name}.n").read_text().split()))
    py = [p.name for p in SEAT.glob("*.py") if re.search(r"^(import gh_read|gh_read = )", p.read_text(), re.M)]
    ok = pag and out.strip() == "claims-autofix,mutation-autofix" and res == {"perm": (1, 1), "trans": (1, 4)} and bool(py)
    return ok, f"pages read={out.strip()} paginate={pag} (rc,reads)={res} python importers={len(py)}"


def c_registry():
    r = Repo()
    r.sh(f"python3 -I {SEAT}/ledger.py --log {r.d}/ledger/cloud-relay.log open reviewer-fire 7 {r.h1} nonce=relay")
    rc, out = r.bus("dispatch", "7", r.h1, "seatA")
    n = r.nonce(out)
    rc2, out2 = r.bus("dispatch", "7", r.h1, "seatB", "--nonce", n, "--model", "opus")
    lines = r.reg()
    board = r.sh(f"python3 -I {SEAT}/ledger.py --log {r.d}/ledger/cloud-relay.log board")[1]
    fm = [bool(re.fullmatch(rf"7 {r.h1} seat{s} {n} \d{{4}}-\d\d-\d\dT[\d:]{{8}}Z {m}", l)) for l, s, m in zip(lines, "AB", ("-", "opus"))]
    pk = r.state / "packets" / f"7-{r.h1}.md"
    ok = rc == rc2 == 0 and fm == [True, True] and f"reviewer-fire 7 {r.h1}" not in board and pk.exists() and "review-packet: " in out
    return ok, f"lines={len(lines)} format={fm} fire-closed={'reviewer-fire 7 ' not in board} packet={pk.exists()}"


def c_dispatch_sig():
    r = Repo()
    rc, out = r.bus("dispatch", "7", r.h1, "s", "--reviewed-head", r.base, "--model", "m", "--past-three", "why", "--harness", "a/b.py")
    last = [l for l in out.splitlines() if l.startswith(("review-packet: ", "bus-nonce: "))]
    rc2, out2 = r.bus("dispatch", "7", r.h1, "s", "--nonce", r.nonce(out), "--harness-file", "/x")
    ok = rc == 0 and rc2 == 0 and last[0].startswith("review-packet: ") and last[1].startswith("bus-nonce: ") and len(r.reg()) == 2
    return ok, f"rc={rc},{rc2} tail={[l.split(':')[0] for l in last]} records={len(r.reg())} (parser also takes --force)"


def c_seatgen():
    r = Repo()
    (r.d / "gen").mkdir()
    (r.d / "gen/roster.gen").write_text("2 1\n")
    a = r.bus("dispatch", "7", r.h1, "s", HPO_STATE_DIR=r.d / "gen", HPO_SEAT_GEN="roster=1")
    n0 = len(r.reg())
    b = r.bus("dispatch", "7", r.h1, "s", HPO_STATE_DIR=r.d / "gen", HPO_SEAT_GEN="roster=2")
    ok = a[0] != 0 and "SUPERSEDED" in a[1] and n0 == 0 and b[0] == 0 and len(r.reg()) == 1
    return ok, f"superseded rc={a[0]} records={n0}; current rc={b[0]} records={len(r.reg())}"


def c_fetchhead():
    r = Repo()
    r.sh(f"git clone -q {r.o} {r.d}/other && cd {r.d}/other && git commit -q --allow-empty -m far && git push -q origin HEAD:refs/heads/far", cwd=r.d)
    far = r.ref("refs/heads/far")
    before = r.sh(f"git cat-file -e {far}^{{commit}}")[0]
    r.git("config", "uploadpack.allowReachableSHA1InWant", "true")
    rc, out = r.bus("dispatch", "7", far, "s")
    after = r.sh(f"git cat-file -e {far}^{{commit}}")[0]
    gone = r.bus("dispatch", "7", "1" * 40, "s")
    ok = before != 0 and rc == 0 and after == 0 and gone[0] != 0 and "not readable" in gone[1]
    return ok, f"absent-before={before != 0} fetched-and-dispatched rc={rc}; unknown sha rc={gone[0]}"


@functools.lru_cache(maxsize=None)
def carry_run():
    import json
    import carry_audit
    r = Repo()
    shutil.copytree(ROOT / "dev/programme/rosters", r.seat / "dev/programme/rosters")
    r.git("add", "dev")
    r.git("commit", "-q", "-m", "roster")
    r.git("push", "-q", "origin", "HEAD:refs/heads/main")
    r.git("fetch", "-q", "origin")

    def run(body):
        (r.d / "body").write_text("HEADREF:fix/zz\n" + body)
        (r.d / "gh").write_text(f"cat {r.d}/body\n")
        return r.bus("dispatch", "7", r.head(), "s", HPO_BUS_GH=f"bash {r.d}/gh")

    bad = run("## Residuals\n\n- the thing stays open. Carry: R99-NOSUCH\n")
    n_bad = len(r.reg())
    groups = carry_audit.load_dests(r.seat, "origin/main").groups
    live = None
    for name in groups:
        out = run(f"## Residuals\n\n- the thing stays open. Carry: {name}\n")[1]
        if "roster op:" in out:
            live = (name, out)
            break
    n_live = len(r.reg())
    clean = run("nothing owed\n")
    nonce = r.nonce(clean[1])
    (r.d / "body").write_text("HEADREF:fix/zz\n## Residuals\n\n- x. Carry: R99-NOSUCH\n")
    again = r.bus("dispatch", "7", r.head(), "s", "--nonce", nonce, HPO_BUS_GH=f"bash {r.d}/gh")
    return bad, n_bad, live, n_live, clean, again


def c_carry_landing():
    bad, n_bad, live, n_live, clean, again = carry_run()
    ok = bad[0] != 0 and n_bad == 0 and "CARRY-MISSING" in bad[1] and live is not None and n_live == 0 and clean[0] == 0 and again[0] == 0
    return ok, f"bad-dest rc={bad[0]} open group lacking id refused with roster op={live is not None} records={n_live}; no carry rc={clean[0]}; --nonce skips gate rc={again[0]}"


def c_review_gate():
    r = Repo()
    a = r.bus("dispatch", "7", r.h1, "s", BUS_CLASSIFY_RC=3)
    call = classifies()[-1]
    b = r.bus("dispatch", "7", r.h1, "s", BUS_CLASSIFY_RC=1)
    c = r.bus("dispatch", "7", r.h1, "s", BUS_CLASSIFY_RC=0)
    rc, out = r.sh(f"python3 {SEAT}/merge_train.py classify {r.h1} --repo o/r --pr 7 --stage review")
    ok = (a[0], b[0], c[0]) == (3, 5, 0) and call == f"classify|{r.h1}|--repo|o/r|--pr|7|--stage|review|" and out.startswith("GREEN") and len(r.reg()) == 1
    return ok, f"wait/red/green rc={a[0]},{b[0]},{c[0]} call ok={call.startswith('classify|')} merge_train honours HPO_CLASSIFY={out.startswith('GREEN')}"


def c_review_carry():
    r = Repo()
    r.git("commit", "-q", "--allow-empty", "-m", "empty")
    h2 = r.publish(r.head())
    r.verdict_ref(31, "merge", r.h1)
    a = r.bus("dispatch", "31", h2, "s", "--reviewed-head", r.h1)
    d = r.bus("dispatch", "31", h2, "s")
    u = r.bus("dispatch", "31", h2, "s", "--reviewed-head", r.h1, HPO_BUS_REMOTE=r.d / "missing.git")
    n0 = len(r.reg())
    r.verdict_ref(31, "blocked", r.h1)
    b = r.bus("dispatch", "31", h2, "s", "--reviewed-head", r.h1)
    ok = a[0] and "review_carry: CARRY" in a[1] and d[0] and "CARRY" in d[1] and u[0] and n0 == 0 and b[0] == 0 and "was blocked" in b[1]
    return bool(ok), f"merge+clean rc={a[0]} derived rc={d[0]} unreadable rc={u[0]} records={n0}; blocked rc={b[0]}"


def c_second_reviewer():
    r = Repo()
    rc, out = r.bus("dispatch", "31", r.h1, "s")
    n = r.nonce(out)
    r.verdict_ref(31, "merge", r.h1)
    a = r.bus("dispatch", "31", r.h1, "s2")
    b = r.bus("dispatch", "31", r.h1, "s2", "--nonce", n)
    ok = a[0] != 0 and "already holds a merge verdict" in a[1] and b[0] == 0 and len(r.reg()) == 2
    return ok, f"new dispatch rc={a[0]}; --nonce rc={b[0]} records={len(r.reg())}"


def c_autofix():
    r = Repo()
    def checks(name, status):
        f = r.d / f"{name}-{status}"
        f.write_text('{"check_runs":[{"name":"%s","status":"%s"}]}' % (name, status))
        return f"cat {f}"
    held = [r.bus("dispatch", "7", r.h1, "s", HPO_BUS_CHECKS=checks(j, s))[0]
            for j in ("mutation-autofix", "closures-autofix", "claims-autofix") for s in ("queued", "in_progress")]
    n0 = len(r.reg())
    done = r.bus("dispatch", "7", r.h1, "s", HPO_BUS_CHECKS=checks("mutation-autofix", "completed"))[0]
    force = r.bus("dispatch", "7", r.h1, "s", "--force", HPO_BUS_CHECKS=checks("claims-autofix", "queued"))[0]
    lines = (r.state / "dispatch-force").read_text().splitlines()
    wf = (ROOT / ".github/workflows/tests.yml").read_text()
    named = all(f"\n  {j}-autofix:" in wf for j in ("mutation", "closures", "claims"))
    ok = held == [3] * 6 and n0 == 0 and done == 0 and force == 0 and len(lines) == 1 and named
    return ok, f"held rc={held} completed rc={done} --force rc={force} dispatch-force lines={len(lines)} jobs exist={named}"


def c_packet():
    r = Repo()
    a = r.bus("dispatch", "7", r.h1, "s", BUS_PACK_REFUSE=1)
    n0 = len(r.reg())
    b = r.bus("dispatch", "7", r.h1, "s", BUS_PACK_UNAVAILABLE=1)
    ok = a[0] == 1 and n0 == 0 and b[0] == 0 and "review-packet: unavailable -- review_packet: UNAVAILABLE: planted" in b[1]
    return ok, f"REFUSE rc={a[0]} records={n0}; UNAVAILABLE rc={b[0]} records={len(r.reg())}"


def c_herestring():
    r = Repo()
    pre = 'set -o pipefail; m=$(printf "x\\n"; head -c 2000000 /dev/zero | tr "\\0" a); '
    pipe = r.sh(pre + 'printf "%s\\n" "$m" | grep -q x')[0]
    here = r.sh(pre + 'grep -q x <<<"$m"')[0]
    used = "grep -q '^review_packet: REFUSE ' <<< \"$pmsg\"" in SRC
    return pipe != 0 and here == 0 and used, f"pipe rc={pipe} here-string rc={here} code uses here-string={used}"


def c_handoff_header():
    r = Repo()
    r.git("push", "-q", "origin", f"{r.h1}:refs/heads/handoff/t1", f"{r.h1}:refs/heads/handoff-body/t1")
    n0, g0 = len(classifies()), len(gh_log())
    rc, out = r.bus("dispatch-handoff", "t1", r.h1, "s", "--pr", "58", BUS_LIVE=r.h1, BUS_CLASSIFY_RC=3)
    ci_read = rc == 3 and len(classifies()) > n0 and len(gh_log()) > g0
    rc2, out2 = r.bus("dispatch-handoff", "t1", r.h1, "s")
    n8 = r.nonce(out2)[:8]
    relay = (SEAT / "cloud_relay.sh").read_text()
    body = relay[relay.index("stale_fixer() {"):]
    body = body[:body.index("\n}\n", body.index("topic_verdict() {")) + 3]
    (r.d / "tv.sh").write_text(body)
    rc3, seen = r.sh(f"level_line() {{ :; }}; last_line() {{ :; }}; . {r.d}/tv.sh; topic_verdict {r.h1} refs/heads/probe/revt-t1-{n8} {r.d}/a {r.d}/b")
    reader = "HELD-NOPR" in seen
    ok = not ci_read and not reader
    return ok, f"dispatch-handoff --pr read gh+CI classify={ci_read} (rc={rc}); cloud_relay.topic_verdict finds the topic: record={reader}"


def _handoff(r, topic="t1"):
    r.git("push", "-q", "origin", f"{r.h1}:refs/heads/handoff/{topic}", f"{r.h1}:refs/heads/handoff-body/{topic}")


def c_handoff_sig():
    r = Repo()
    _handoff(r)
    rc, out = r.bus("dispatch-handoff", "t1", r.h1, "s", "--model", "m1")
    n = r.nonce(out)
    ok = rc == 0 and len(r.reg()) == 1 and r.reg()[0].startswith(f"topic:t1 {r.h1} s {n} ") and r.reg()[0].endswith(" m1")
    return ok, f"rc={rc} record starts topic:t1={r.reg()[0].startswith('topic:t1 ')} nonce printed={bool(n)}"


def c_rekey_known():
    r = Repo()
    _handoff(r)
    g0 = len(gh_log())
    r.bus("dispatch-handoff", "t1", r.h1, "s")
    nogh = len(gh_log()) == g0
    r2 = Repo()
    _handoff(r2)
    (r2.state / "rekeyed").write_text(f"t1 {r2.h1} 58\n")
    rc, out = r2.bus("dispatch-handoff", "t1", r2.h1, "s", BUS_LIVE=r2.h1)
    keyed = any(l.startswith(f"58 {r2.h1} s ") for l in r2.reg())
    return nogh and keyed, f"no PR known: gh calls 0={nogh}; rekeyed line alone keys #58={keyed}"


def c_row_carries():
    r = Repo()
    hand = r.h1
    r.git("checkout", "-q", "-b", "m", r.base)
    r.commit("main-moves.txt")
    r.git("push", "-q", "origin", "HEAD:refs/heads/main")
    r.git("fetch", "-q", "origin")
    r.git("checkout", "-q", "main")
    r.git("merge", "-q", "--no-ff", "-m", "Merge remote-tracking branch 'origin/main' into main", "origin/main")
    r.sh(f"ROOT={ROOT}; . {SEAT}/delivery_row.sh; commit_row . 58 \"$(row_line 58 o/r title G)\"")
    rc, out = r.sh(f"python3 -I {SEAT}/review_carry.py {hand} {r.publish(r.head())} --verdict-only")
    op = (SEAT / "open_pr.sh").read_text()
    does = bool(re.search(r"^MERGE_OK=; merge_main_with_drivers \. origin/main", op, re.M) and re.search(r"^commit_row \. \$N ", op, re.M))
    return rc == 0 and does, f"open_pr.sh merges main and commits a row={does}; review_carry over handoff..merge+row rc={rc}"


def c_pr_keys():
    r = Repo()
    _handoff(r)
    (r.d / "ghl").write_text(f"echo {r.h1}\n")
    rc, out = r.bus("dispatch-handoff", "t1", r.h1, "s", "--pr", "57", HPO_BUS_GH=f"bash {r.d}/ghl")
    keyed = any(l.startswith(f"57 {r.h1} s {r.nonce(out)} ") for l in r.reg())
    return rc == 0 and keyed, f"rc={rc} record under #57 at dispatch={keyed}"


@functools.lru_cache(maxsize=None)
def rekey_run():
    r = Repo()
    _handoff(r)
    r.bus("dispatch-handoff", "t1", r.h1, "s")
    a = r.bus("rekey", "t1", "55")
    n1 = len(r.reg())
    b = r.bus("rekey", "t1", "55")
    n2 = len(r.reg())
    c = r.bus("rekey", "never", "56")
    return r, a, n1, b, n2, c


def c_rekey():
    r, a, n1, b, n2, c = rekey_run()
    ok = a[0] == 0 and r.reg()[1].startswith(f"55 {r.h1} ") and c[0] == 3 and len(r.reg()) == 2
    return ok, f"rekey rc={a[0]} records={n1}; topic with none rc={c[0]}"


def c_idempotent():
    r, a, n1, b, n2, c = rekey_run()
    return b[0] == 0 and n1 == n2 == 2 and "(0 record(s) added)" in b[1], f"records {n1}->{n2}: {b[1].strip()}"


# ------------------------------------------------------------------ confirm, post, watch
@functools.lru_cache(maxsize=None)
def confirmed():
    r = Repo()
    rev = r.propose(7, r.h1, model="opus")
    # A poster that also records whether the per-PR lock stood while it ran.
    (r.d / "poster").write_text(f"#!/bin/bash\n[ -d {r.state}/confirm.7.lock ] && echo held > {r.d}/lockseen\nexec {W()}/poster \"$@\"\n")
    (r.d / "poster").chmod(0o755)
    res = r.bus("confirm", "7", rev, HPO_BUS_POSTER=r.d / "poster")
    return r, rev, res, r.ref("refs/heads/verdict/7")


def c_confirm():
    r, rev, res, v = confirmed()
    signed = "bus-signature: " in r.sh(f"git --git-dir {r.o} log -1 --format=%B {v}")[1]
    ok = res[0] == 0 and signed and f"BUS posted 7 {v} Fix review: merge" in res[1]
    return ok, f"rc={res[0]} verdict/7 signed={signed} posted={'BUS posted 7' in res[1]}"


def c_confirm_locked():
    r, rev, res, v = confirmed()
    seen, after = (r.d / "lockseen").exists(), (r.state / "confirm.7.lock").exists()
    return seen and not after, f"lock present while posting={seen}, after={after}"


def c_lock():
    r, rev, res, v = confirmed()
    lk = r.state / "confirm.7.lock"
    mark = r.d / "waitmark"
    live = subprocess.Popen(["sleep", "30"])
    lk.mkdir(exist_ok=True)
    (lk / "pid").write_text(f"{live.pid}\n")
    p = subprocess.Popen(["bash", str(BUS), "confirm", "7", rev], cwd=r.seat, env=r.env(HPO_BUS_WAIT_MARK=mark),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        if mark.exists():
            break
        time.sleep(0.1)
    time.sleep(0.5)
    waited = p.poll() is None
    live.kill()
    live.wait()
    p.wait(timeout=30)
    lk.mkdir(exist_ok=True)
    (lk / "pid").write_text("999999999\n")
    dead = r.bus("confirm", "7", rev)
    ok = waited and "(a replay)" in dead[1] and not lk.exists()
    return ok, f"live holder: waiting={waited}; dead holder taken over rc={dead[0]} released={not lk.exists()}"


def c_pidsettle():
    r, rev, res, v = confirmed()
    lk = r.state / "confirm.7.lock"
    out = {}
    for polls in ("", "0"):
        lk.mkdir(exist_ok=True)
        (lk / "pid").write_text("")
        t = time.time()
        r.bus("confirm", "7", rev, **({"HPO_BUS_PID_SETTLE": polls} if polls else {}))
        out[polls or "default"] = round(time.time() - t, 1)
    d = out["default"] - out["0"]
    return 1.6 < d < 4 and not lk.exists(), f"empty pid file: default minus 0 polls = {d:.1f} s"


def c_waitmark():
    ok, _ = c_lock()
    uses = bool(re.search(r"^\s*HPO_BUS_WAIT_MARK=\$W/waiting34 ", SRC, re.M))
    return ok and uses, f"mark written while waiting={ok}; self-test sets it={uses}"


def c_replay_move():
    r = Repo()
    rev = r.propose(7, r.h1)
    a = r.bus("confirm", "7", rev)
    v = r.ref("refs/heads/verdict/7")
    # post_verdict's own refusal, reached by removing the replay pre-check from a copy of confirm_locked
    body = SRC[SRC.index("confirm_locked() {"):]
    body = body[:body.index("\n}\n") + 3]
    cut = re.sub(r'  if grep -qxF -- "\$pr \$tree".*?\n  fi\n', "", body, flags=re.S)
    assert cut != body
    (r.d / "nocheck.sh").write_text(cut)
    rc, out = r.sh(funcs() + f". {r.d}/nocheck.sh; confirm 7 {rev}")
    after = r.ref("refs/heads/verdict/7")
    return after != v, f"without the pre-check a replay is refused ({'already posted' in out}) and verdict/7 moved={after != v}"


def c_model():
    r, rev, res, v = confirmed()
    m = "bus-model: opus" in r.sh(f"git --git-dir {r.o} log -1 --format=%B {v}")[1]
    r2 = Repo()
    rev2 = r2.propose(7, r2.h1)
    r2.bus("confirm", "7", rev2)
    none = "bus-model" not in r2.sh(f"git --git-dir {r2.o} log -1 --format=%B verdict/7")[1]
    reads = "bus-model" in (SEAT / "review_strength.py").read_text()
    return m and none and reads, f"recorded model signed={m}; unrecorded omitted={none}; review_strength reads it={reads}"


def c_readback():
    r = Repo()
    a = r.bus("confirm", "7", r.propose(7, r.h1), BUS_POSTED_MISS=1)
    b = r.bus("confirm", "8", r.propose(8, r.h1), BUS_TEST_POSTER_FAIL=1)
    r.bus("confirm", "9", (p := r.propose(9, r.h1)))
    c = r.bus("confirm", "9", p)
    (r.d / "unread").write_text("echo cannot read; exit 2\n")
    d = r.bus("confirm", "10", r.propose(10, r.h1), HPO_BUS_POSTED=f"bash {r.d}/unread")
    ok = (all("BUS signed-not-posted" in x[1] and "\nBUS posted" not in "\n" + x[1] and x[0] == 1 for x in (a, b))
          and "signed-not-posted" not in c[1] and d[0] == 0 and "BUS posted 10" in d[1] and "could not confirm" in d[1])
    return ok, f"miss rc={a[0]} refused rc={b[0]} replay rc={c[0]} unreadable rc={d[0]}"


def c_confirm_post_rc():
    r, rev, res, v = confirmed()
    a = r.sh(funcs() + f"confirm_post 7 {v}")
    r2 = Repo()
    x = r2.bus("confirm", "7", r2.propose(7, r2.h1, word="blocked"))
    return res[0] == 0 and x[0] == 0 and a[0] == 1 and "already posted" in a[1], f"merge rc={res[0]} blocked rc={x[0]} already-posted rc={a[0]}"


def c_watch_once():
    r = Repo()
    a = r.sh(funcs() + "watch_once 0")[0]
    b = r.sh(funcs() + "watch_once 0")[0]
    r.git("push", "-q", "origin", f"{r.h1}:refs/heads/handoff/w")
    c = r.sh(funcs() + "watch_once 0")
    d = r.sh(funcs() + "watch_once 0", HPO_BUS_REMOTE=r.d / "nope.git")[0]
    ok = (a, b, c[0], d) == (3, 3, 0, 1) and f"BUS handoff w {r.h1}" in c[1]
    return ok, f"baseline,quiet,event,error rc={a},{b},{c[0]},{d}"


def c_watch_lock():
    r = Repo()
    lk = r.state / "watch.lock"
    lk.mkdir()
    (lk / "pid").write_text(f"{os.getpid()}\n")
    a = r.bus("watch", "--once")
    (lk / "pid").write_text("999999999\n")
    b = r.bus("watch", "--once")
    ok = a[0] == 1 and "another watcher" in a[1] and b[0] == 0 and not lk.exists()
    return ok, f"live holder rc={a[0]}; dead holder rc={b[0]}; lock released={not lk.exists()}"


# ------------------------------------------------------------------ orphans
@functools.lru_cache(maxsize=None)
def orph():
    r = Repo()
    hs, now = {}, int(time.time())

    def mk(topic, start=None, age_h=10, name=None, body=True, push=True):
        r.git("checkout", "-q", "--detach", start or r.base)
        (r.seat / (name or topic + ".txt")).write_text(topic + "\n")
        r.git("add", "-A")
        r.sh(f"GIT_COMMITTER_DATE='@{now - age_h * 3600} +0000' git commit -q -m {topic}")
        h = r.head()
        hs[topic] = h
        if push:
            refs = [f"{h}:refs/heads/handoff/{topic}"] + ([f"{h}:refs/heads/handoff-body/{topic}"] if body else [])
            r.git("push", "-q", "origin", *refs)
        return h

    def fix(n, h):
        r.git("push", "-q", "origin", f"{h}:refs/heads/fix/{n}")

    mk("strand")
    mk("young", age_h=0)
    mk("future", age_h=-10)
    mk("nobody", body=False)
    fix("named", mk("named"))
    old = mk("behind", push=False)
    fix("behind", old)
    mk("behind", start=old, name="behind2.txt")
    fix("r7-dep-x", mk("dep", push=False))
    fix("dep2", mk("other-dep2", push=False, name="od.txt"))
    o = mk("r7-pre", push=False)
    fix("pre", o)
    mk("r7-pre", start=o, name="pre2.txt")
    fix("full", mk("r9-full", push=False, name="full.txt"))
    r.git("checkout", "-q", "--detach", hs["r9-full"])
    r.commit("full2.txt")
    r.git("push", "-q", "-f", "origin", "HEAD:refs/heads/fix/full")
    r.git("push", "-q", "origin", f"{hs['r9-full']}:refs/heads/handoff/r9-full", f"{hs['r9-full']}:refs/heads/handoff-body/r9-full")
    fix("carrier", mk("anc", push=False, name="anc.txt"))
    r.git("push", "-q", "origin", f"{hs['anc']}:refs/heads/handoff/anc", f"{hs['anc']}:refs/heads/handoff-body/anc")
    mk("landed", name="landed.txt")
    mk("merged", name="merged.txt")
    e = mk("emptynet", push=False)
    r.git("rm", "-q", "emptynet.txt")
    r.sh(f"GIT_COMMITTER_DATE='@{now - 36000} +0000' git commit -q -m revert")
    hs["emptynet"] = r.head()
    r.git("push", "-q", "origin", f"HEAD:refs/heads/handoff/emptynet", "HEAD:refs/heads/handoff-body/emptynet")
    # main gains the `landed` change under another commit
    r.git("checkout", "-q", "--detach", r.base)
    (r.seat / "landed.txt").write_text("landed\n")
    r.git("add", "-A")
    r.git("commit", "-q", "-m", "recovered")
    r.git("push", "-q", "origin", "HEAD:refs/heads/main")
    (r.d / "merged").write_text(f"printf 'fix/merged\\t{now}\\n'\n")
    return r, hs, f"bash {r.d}/merged"


@functools.lru_cache(maxsize=None)
def orun(*args, unread=False):
    r, hs, merged = orph()
    rc, out = r.bus("orphans", *args, HPO_BUS_MERGED="false" if unread else merged)
    lines = {l.split()[1]: l for l in out.splitlines() if l.startswith(("ORPHAN ", "SUPERSEDED "))}
    return rc, out, lines


def c_orphans_sig():
    rc, out, L = orun()
    r, hs, _ = orph()
    clean = r.bus("orphans", "--min-age-h", "1000", HPO_BUS_MERGED="true")
    flags = [orun(*a)[0] for a in (("--no-body",), ("--no-ancestry",), ("--no-content",), ("--exclude-topic", "strand"))]
    one = all(out.count(f" {hs[t]} ") == 1 for t, l in L.items())
    ok = rc == 1 and L["strand"].startswith("ORPHAN ") and one and clean[0] == 0 and "strand" not in orun("--exclude-topic", "strand")[2] and "nobody" in orun("--no-body")[2]
    return ok, f"rc with stranded={rc}, with none={clean[0]}, one line per topic={one}, flag runs rc={flags}"


def c_fetch():
    r = Repo()
    r.git("push", "-q", "origin", f"{r.h1}:refs/heads/handoff/a", f"{r.h1}:refs/heads/fix/z")
    r.bus("orphans", HPO_BUS_MERGED="true")
    r.git("push", "-q", "-f", "origin", f"{r.base}:refs/heads/handoff/a")
    r.git("push", "-q", "origin", ":refs/heads/fix/z")
    b = r.bus("orphans", HPO_BUS_MERGED="true")
    refs = r.git("for-each-ref", "--format=%(refname) %(objectname)", "refs/hpo-orphans/")
    c = r.bus("orphans", HPO_BUS_REMOTE=r.d / "nope.git")
    ok = b[0] == 0 and f"refs/hpo-orphans/handoff/a {r.base}" in refs and "fix/z" not in refs and c[0] == 1 and "could not fetch" in c[1]
    return ok, f"non-ff rewrite rc={b[0]} mirrored, pruned fix/z={'fix/z' not in refs}; dead remote rc={c[0]}"


def c_landed():
    rc, out, L = orun()
    r, hs, _ = orph()
    q = r.sh(f"printf '%s\\n' {hs['anc']} {hs['strand']} {hs['landed']} | python3 -I {SEAT}/ledger.py landed {r.ref('refs/heads/main')} {r.ref('refs/heads/fix/carrier')}")[1].split("\n")
    calls = len(re.findall(r'ledger\.py" landed ', SRC))
    fmt = q[0] == f"{hs['anc']} ancestor" and q[1] == f"{hs['strand']} -" and q[2].startswith(f"{hs['landed']} ")
    same = "landed(" in (SEAT / "ledger.py").read_text().split("def handoff_level(")[1].split("\ndef ")[0]
    return fmt and calls == 1 and same, f"output={[l.split()[1] for l in q if l]} calls in bus.sh={calls} level uses landed()={same}"


def c_merged():
    rc, out, L = orun()
    rc2, out2, L2 = orun(unread=True)
    ok = "merged" not in L and "merged pull requests unread" in out2 and set(L) <= set(L2) and "merged" in L2
    return ok, f"listed merge discharges={'merged' not in L}; unread: warned={'unread' in out2}, lines {len(L)}->{len(L2)} (superset={set(L) <= set(L2)})"


def c_heredoc():
    r = Repo()
    a = r.sh("n=0; while read -r x; do n=$((n+1)); done <<EOF\na\nb\nEOF\necho $n")[1].strip()
    b = r.sh("n=0; printf 'a\\nb\\n' | while read -r x; do n=$((n+1)); done; echo $n")[1].strip()
    code = "  done <<EOF\n$(git for-each-ref --format='%(refname) %(objectname)' \"$ns/handoff/\")\nEOF" in SRC
    s = re.search(r"skipped .*named=(\d+)", orun()[1])
    return a == "2" and b == "0" and code and int(s.group(1)) > 0, f"heredoc count={a} pipe count={b}; summary named={s.group(1)}"


def c_owed():
    rc, out, L = orun()
    pre = "git cat-file -e \"$PR_BT:BODY.md\" 2>/dev/null || pr_refuse" in (SEAT / "open_pr.sh").read_text()
    ok = "nobody" not in L and "nobody" in orun("--no-body")[2] and pre
    return ok, f"no body ref: unlisted={'nobody' not in L}; open_pr.sh refuses without BODY.md={pre}"


def c_name_half():
    rc, out, L = orun()
    ok = "named" not in L and L.get("behind", "").endswith("repair=update") and "r9-full" in orun("--no-ancestry")[2] and "named" not in orun("--no-ancestry")[2]
    return ok, f"exact name carrying tip skipped={'named' not in L}; behind={L.get('behind', '').split()[-1:]}; de-prefixed head carrying tip listed by the name half alone={'r9-full' in orun('--no-ancestry')[2]}"


def c_ancestry_half():
    rc, out, L = orun()
    L2 = orun("--no-ancestry")[2]
    ok = "anc" not in L and "named" not in L
    return ok and set(L) < set(L2), f"tip inside a fix/* head skipped={'anc' not in L}; --no-ancestry lines {len(L)}->{len(L2)}"


def c_aged():
    rc, out, L = orun()
    L2 = orun("--min-age-h", "0")[2]
    ok = "young" not in L and "future" not in L and "young" in L2 and "strand" in L
    return ok, f"young skipped={'young' not in L}; future-stamped skipped={'future' not in L}"


def c_superseded():
    rc, out, L = orun()
    r, hs, _ = orph()
    only = r.bus("orphans", *sum((["--exclude-topic", t] for t in hs if t != "landed"), []), HPO_BUS_MERGED="true")
    ok = L["landed"].startswith("SUPERSEDED ") and only[0] == 0 and "SUPERSEDED landed " in only[1]
    return ok, f"main-carried change -> SUPERSEDED, run rc={only[0]} (an empty-net-change tip prints {L['emptynet'].split()[0]})"


def c_repair_word():
    rc, out, L = orun()
    words = {t: L[t].split("repair=")[1] for t in ("behind", "r7-pre") if t in L}
    op = (SEAT / "open_pr.sh").read_text()
    spell = re.findall(r"BR=(fix/\$T|\$BR-pr|\$\{BR:-fix/\$T\}|\$\{T#[^}]*\})", op)
    deprefix = "#r[0-9]" in op
    ok = words == {"behind": "update", "r7-pre": "update"} and deprefix
    return ok, f"repair words={words}; open_pr.sh branch spellings={spell}, de-prefixes the topic={deprefix}"


def c_orphan_base():
    rc, out, L = orun()
    line = re.search(r'^  git -C "\$W/seat" push -q origin :refs/heads/handoff/ht1 :refs/heads/handoff-body/ht1', SRC, re.M)
    r = Repo()
    _handoff(r, "ht1")
    r.sh("GIT_COMMITTER_DATE='@1000000000 +0000' git commit -q --amend --no-edit")
    r.h1 = r.head()
    r.git("push", "-q", "-f", "origin", f"{r.h1}:refs/heads/handoff/ht1", f"{r.h1}:refs/heads/handoff-body/ht1")
    a = r.bus("orphans", HPO_BUS_MERGED="true")[0]
    r.git("push", "-q", "origin", ":refs/heads/handoff/ht1", ":refs/heads/handoff-body/ht1")
    b = r.bus("orphans", HPO_BUS_MERGED="true")[0]
    return bool(line) and (a, b) == (1, 0), f"leftover ht1 ref makes orphans rc={a}, deleted rc={b}"


# ------------------------------------------------------------------ the self-test's helpers and stubs
def c_expect():
    r = Repo()
    defs = SRC[SRC.index("  ok() { pass="):SRC.index("  # A probe reads $out")]
    (r.d / "e.sh").write_text(defs)
    out = r.sh(f"pass=0 fail=0; . {r.d}/e.sh; expect yes 0; expect no 1; echo $pass/$fail")[1]
    return out.split() == ["ok", "yes", "FAIL", "no", "1/1"], out.replace("\n", " ")


def c_probe_pipe():
    r = Repo()
    pre = 'set -o pipefail; trap "" PIPE; out=$(printf "x\\n"; head -c 2000000 /dev/zero | tr "\\0" a); '
    pipe = r.sh(pre + 'echo "$out" | grep -q x')
    here = r.sh(pre + 'grep -q x <<<"$out"')
    bad = [l for l in SRC.splitlines() if re.search(r'echo "\$out" \| grep -q', l) and not l.lstrip().startswith("#")]
    return pipe[0] != 0 and here[0] == 0 and not bad, f"echo|grep -q rc={pipe[0]} here-string rc={here[0]} code lines piping={len(bad)}"


def c_hermetic():
    r = Repo()
    (r.d / "g").write_text("[x]\n y = 1\n")
    rc, out = r.sh(f". {ROOT}/tests/throwaway_git.sh; export GIT_CONFIG_GLOBAL={r.d}/g; unset GIT_CONFIG_NOSYSTEM; throwaway_git_env; git config --list --show-origin")
    files = sorted({l.split("\t")[0] for l in out.splitlines() if l.startswith("file:") and "file:.git/config" not in l})
    ok = not files and "gc.auto=0" in out and "maintenance.auto=false" in out and '. "$ROOT/tests/throwaway_git.sh" && throwaway_git_env' in SRC
    return ok, f"global/system config files read={files}; auto-maintenance off={'gc.auto=0' in out}"


def c_rows_comment():
    r = Repo()
    loop = re.search(r"  for n in (7 9 .*?); do\n", SRC).group(1)
    nums = r.sh(f"echo {loop}")[1].split()
    a = r.bus("dispatch", "7", r.base, "s")
    ok = a[0] != 0 and nums == ["7", "9", "12", "21", "22", "24"]
    return ok, f"dispatch at a head with no row rc={a[0]}; fixture writes {len(nums)} rows"


def c_poster_stub():
    r = Repo()
    (r.d / "body").write_text("B\n")
    r.sh(f"{W()}/poster o/r 4 {r.d}/body", BUS_TEST_CALLS=r.d / "c", BUS_TEST_LAST=r.d / "l")
    got = ((r.d / "c").read_text(), (r.d / "l").read_text())
    return got == (f"o/r 4 {r.d}/body\n", "B\n"), "args and body file copied"


def c_poster_gate():
    r = Repo()
    g = r.d / "gate"
    p = subprocess.Popen(["bash", str(W() / "poster"), "o/r", "4", str(W() / "poster")],
                         env=r.env(BUS_TEST_POSTER_GATE=g, BUS_TEST_CALLS=r.d / "c", BUS_TEST_LAST=r.d / "l"))
    for _ in range(50):
        if Path(f"{g}.in").exists():
            break
        time.sleep(0.1)
    time.sleep(0.4)
    held = p.poll() is None
    g.touch()
    rc = p.wait(timeout=10)
    return held and rc == 0, f"blocked until gate exists={held}, rc after={rc}"


def c_packer_stub():
    r = Repo()
    o = r.d / "p.md"
    r.sh(f"bash {W()}/packer render --head aaa --out {o}")
    a = o.read_text()
    r.sh(f"bash {W()}/packer render --head aaa --out {o}", BUS_PACK_HEAD="bbb")
    b = o.read_text()
    c = r.sh(f"bash {W()}/packer render --head aaa --out {o}", BUS_PACK_REFUSE=1)[0]
    return "head: aaa" in a and "head: bbb" in b and c == 1, f"named head, override, refuse rc={c}"


def c_classifier_stub():
    r = Repo()
    cmd = f"bash {W()}/classifier classify h --repo o/r --pr 1 --stage review"
    a = r.sh(cmd)
    b = r.sh(cmd, BUS_CLASSIFY_RC=1)
    c = r.sh(cmd, BUS_CLASSIFY_RC=1, BUS_CLASSIFY_CAUSE="moved")
    ok = a[0] == 0 and a[1].startswith("GREEN h ") and b[0] == 1 and "cause: red-introduced" in b[1] and "cause: moved" in c[1]
    return ok, f"default rc={a[0]} GREEN; rc=1 default cause red-introduced; CAUSE override honoured"


def c_red_at():
    r = Repo()
    a = r.sh(f"bash {W()}/classifier classify h1 --repo o/r", BUS_CLASSIFY_RED_AT="h1")[0]
    b = r.sh(f"bash {W()}/classifier classify h2 --repo o/r", BUS_CLASSIFY_RED_AT="h1")[0]
    used = "BUS_CLASSIFY_RED_AT=$2 run confirm" in SRC
    return (a, b) == (1, 0) and used, f"named head rc={a}, other rc={b}; used by the carry arms={used}"


def c_inherited_stub():
    r = Repo()
    a = r.sh(f"bash {W()}/inherited")
    b = r.sh(f"bash {W()}/inherited", BUS_INHERITED_RC=1)
    c = r.sh(f"bash {W()}/inherited", BUS_INHERITED_RC=2)
    ok = a == (0, "CLEAR\n") and b[0] == 1 and b[1].startswith("INHERITED") and c[0] == 2
    return ok, f"default {a[1].strip()}, rc1 INHERITED, rc2 {c[1].strip()}"


def c_posted_stub():
    r = Repo()
    (r.d / "c").write_text("o/r 7 x\n")
    cmd = f"bash {W()}/posted posted-verdict %s --repo o/r"
    a = r.sh(cmd % 7, BUS_TEST_CALLS=r.d / "c")
    b = r.sh(cmd % 8, BUS_TEST_CALLS=r.d / "c")
    c = r.sh(cmd % 7, BUS_TEST_CALLS=r.d / "c", BUS_POSTED_MISS=1)
    ok = (a[0], b[0], c[0]) == (0, 1, 1) and "not posted" in b[1]
    return ok, f"called/uncalled/MISS rc={a[0]},{b[0]},{c[0]}"


def c_identities():
    r = Repo()
    k = {n: (W() / n / "identity-approver.pem") for n in ("ap", "fx", "noid")}
    a = [r.sh(funcs() + "approver_key", HPO_IDENTITY_DIR=W() / n)[0] for n in ("ap", "fx", "noid")]
    wired = "HPO_IDENTITY_DIR=${BUS_ID:-$W/ap}" in SRC and "seat() { BUS_ID=$W/noid run" in SRC
    ok = a == [0, 0, 1] and wired and k["ap"].read_bytes() != k["fx"].read_bytes()
    return ok, f"key found ap,fx,noid rc={a}; run() takes BUS_ID={wired}"


def c_home():
    r = Repo()
    defs = SRC[SRC.index("  RH=$HOME\n"):SRC.index("  seat() { BUS_ID=")]
    (r.d / "run.sh").write_text(defs)
    (r.d / "root/tools/audit/seat").mkdir(parents=True)
    (r.d / "root/tools/audit/seat/bus.sh").write_text('echo "$HOME|$HPO_STATE_DIR|$HPO_BUS_STATE"\n')
    out = r.sh(f"unset HPO_STATE_DIR; HOME=/realhome; W={r.d}; ROOT={r.d}/root; . {r.d}/run.sh; mkdir -p {r.d}/seat; run")[1].strip()
    rel = r.sh(funcs() + f"home_rel {r.d}/state/x", HOME=r.d)[1].strip()
    ok = out == f"{r.d}|/realhome/.local/state/hpo|{r.d}/state" and rel == "~/state/x"
    return ok, f"run(): HOME=scratch, HPO_STATE_DIR=<real home>/.local/state/hpo; home_rel -> {rel}"


def c_raw():
    r = Repo()
    defs = SRC[SRC.index("  raw() {\n"):]
    (r.d / "raw.sh").write_text(defs[:defs.index("\n  }\n") + 5])
    sha = r.sh(f"W={r.d}; . {r.d}/raw.sh; echo v | raw abc msg")[1].strip()
    on = subprocess.run(["git", "--git-dir", str(r.o), "cat-file", "-e", sha], capture_output=True).returncode == 0
    tree = r.git("ls-tree", "-r", "--name-only", sha).split()
    return on and tree == ["VERDICT.md", "evidence/run.log"], f"tree={tree}; commit present in origin={on}"


def c_xpin():
    r = Repo()
    pin = '  if [ -f "$ROOT/tools/audit/app_comment.sh" ]; then POSTER=$ROOT/tools/audit/app_comment.sh; else POSTER=$ROOT/tools/pr/app_comment.sh; fi'
    lines = SRC.splitlines()
    full, sub = sum(l == pin for l in lines), sum(pin.strip() in l for l in lines)
    return full == 1 and sub >= 2, f"whole-line matches={full}, substring matches={sub}"


def c_forgeries():
    r = Repo()
    (r.d / "v").write_text(f"Fix review: merge {r.h1}\n\nbus-nonce: {'0' * 32}\n")
    (r.d / "ev").mkdir()
    (r.d / "ev/l").write_text(r.h1)
    p = r.bus("push-verdict", "11", str(r.d / "v"), str(r.d / "ev"))
    r.bus("watch", "--once")
    for fam, pr in (("review", 11), ("verdict", 12)):
        sha = _forge(r, f"Fix review: merge {r.h1}\n\nbus-nonce: {'0' * 32}\n", f"verdict: #{pr} forged")
        r.git("push", "-q", "origin", f"{sha}:refs/heads/{fam}/{pr}")
    n0 = (W() / "calls").read_text().count("\n")
    out = r.bus("watch", "--once", "--post")[1]
    posted = (W() / "calls").read_text().count("\n") - n0
    ok = p[0] != 0 and "BUS undispatched 11" in out and "BUS unsigned 12" in out and posted == 0
    return ok, f"push-verdict undispatched rc={p[0]}; hand-made refs posted={posted}"


def _forge(r, verdict, msg, parent_msg=None):
    (r.d / "f.md").write_text(verdict)
    (r.d / "f.log").write_text(f"measured at {r.h1}\n")
    script = (f"b=$(git hash-object -w {r.d}/f.md); l=$(git hash-object -w {r.d}/f.log); "
              "e=$(printf '100644 blob %s\\trun.log\\n' $l | git mktree); "
              "t=$(printf '100644 blob %s\\tVERDICT.md\\n040000 tree %s\\tevidence\\n' $b $e | git mktree); "
              f"git commit-tree $t -F {r.d}/f.msg")
    (r.d / "f.msg").write_text(msg)
    return r.sh(script)[1].strip()


def c_wrong_key():
    r = Repo()
    sha = _forge(r, f"Fix review: merge {r.h1}\n", "x")
    tree = r.git("rev-parse", sha + "^{tree}")
    res = {}
    for who in ("fx", "ap"):
        sig = r.sh(f"printf 'hpo-bus verdict 13 %s\\n' {tree} | openssl dgst -sha256 -sign {W()}/{who}/identity-approver.pem | openssl base64 -A")[1].strip()
        c = r.git("commit-tree", tree, "-m", f"verdict: #13\n\nbus-signature: {sig}")
        res[who] = r.sh(funcs() + f"signed_by_approver 13 {c}")[0]
    return res == {"fx": 1, "ap": 0}, f"signature check rc: other key={res['fx']}, approver key={res['ap']}"


def c_close():
    r = Repo()
    lg = f"python3 -I {SEAT}/ledger.py --log {r.d}/ledger/cloud-relay.log"
    r.sh(f"{lg} open reviewer-fire 7 {r.h1} nonce=relay; {lg} open reviewer-fire 7 {r.base} nonce=relay")
    r.bus("dispatch", "7", r.h1, "s")
    board = r.sh(f"{lg} board")[1]
    a, b = f"reviewer-fire 7 {r.h1}" in board, f"reviewer-fire 7 {r.base}" in board
    return not a and b, f"open after dispatch: at head={a}, at another head={b}"


def c_dhid():
    r = Repo()
    r.verdict_ref(7, "merge", r.h1)
    a = r.bus("dispatch", "7", r.h1, "s")
    body = SRC[SRC.index("  dhid() {"):]
    (r.d / "dhid.sh").write_text(body[:body.index("return $rc; }") + 13] + "\n")
    before = r.ref("refs/heads/verdict/7")
    b = r.sh(f"W={r.d}; tip() {{ git -C {r.o} rev-parse \"$1\"; }}; run() {{ bash {BUS} \"$@\"; }}; . {r.d}/dhid.sh; dhid 7 {r.h1} s")
    ok = a[0] != 0 and b[0] == 0 and r.ref("refs/heads/verdict/7") == before
    return ok, f"merge verdict at head: dispatch rc={a[0]}; through dhid rc={b[0]}, ref restored={r.ref('refs/heads/verdict/7') == before}"


def c_norow():
    r = Repo()
    a = r.bus("dispatch", "7", r.base, "s")
    wired = "norow=$(git -C \"$W/seat\" rev-parse HEAD~2)" in SRC
    return a[0] == 0 and wired, f"dispatch at a rowless head rc={a[0]}; norow is HEAD~2 (the base)={wired}"


def c_carry_pair():
    r = Repo()
    r.git("checkout", "-q", "-b", "m", r.base)
    adv = r.commit("main-move.txt")
    r.git("push", "-q", "origin", "HEAD:refs/heads/main")
    r.git("fetch", "-q", "origin")
    r.git("checkout", "-q", "--detach", r.h1)
    r.git("merge", "-q", "--no-ff", "-m", "Merge remote-tracking branch 'origin/main' into x", adv)
    hm = r.publish(r.head())
    r.git("checkout", "-q", "--detach", r.h1)
    h2c = r.publish(r.commit("code.py"))
    r.verdict_ref(31, "merge", r.h1)
    a = r.bus("dispatch", "31", hm, "s", "--reviewed-head", r.h1)
    b = r.bus("dispatch", "31", h2c, "s", "--reviewed-head", r.h1)
    restore = 'push -q -f origin "$cbase:refs/heads/main"' in SRC
    return a[0] != 0 and "CARRY" in a[1] and b[0] == 0 and restore, f"merge-only move rc={a[0]}; code line rc={b[0]}; arm restores main={restore}"


def c_latest_wins():
    r = Repo()
    r.git("commit", "-q", "--allow-empty", "-m", "e")
    h2 = r.publish(r.head())
    res = []
    for seq in (("merge", "blocked"), ("blocked", "merge")):
        pr = 31 + len(res)
        for w in seq:
            r.verdict_ref(pr, w, r.h1)
        r.verdict_ref(pr, "blocked", h2 if seq[1] == "merge" else r.base)
        res.append(r.bus("dispatch", str(pr), h2, "s", "--reviewed-head", r.h1)[0])
    return res[0] == 0 and res[1] != 0, f"merge-then-blocked rc={res[0]}, blocked-then-merge rc={res[1]} (later commit for another head ignored)"


def c_derive():
    r = Repo()
    r.git("commit", "-q", "--allow-empty", "-m", "e")
    h2 = r.publish(r.head())
    r.verdict_ref(31, "merge", r.h1)
    r.verdict_ref(31, "blocked", r.base)
    a = r.bus("dispatch", "31", h2, "s")
    return a[0] != 0 and r.h1 in a[1] and "CARRY" in a[1], f"no --reviewed-head rc={a[0]}, names the merge-verdict head={r.h1 in a[1]}"


def c_empty_carries():
    r = Repo()
    r.git("commit", "-q", "--allow-empty", "-m", "e")
    e = r.publish(r.head())
    a = r.sh(f"python3 -I {SEAT}/review_carry.py {r.h1} {e} --verdict-only")[0]
    c = r.publish(r.commit("code.py"))
    b = r.sh(f"python3 -I {SEAT}/review_carry.py {r.h1} {c} --verdict-only")[0]
    return (a, b) == (0, 1), f"empty commit rc={a} (CARRY), with a code line rc={b}"


def c_handoff_arm():
    ok, res = c_rekey()
    op = (SEAT / "open_pr.sh").read_text()
    calls = bool(re.search(r'^bash "\$SEAT/bus\.sh" rekey "\$T" "\$N"', op, re.M))
    return ok and calls, f"{res}; open_pr.sh runs rekey={calls}"


def c_live_head():
    r = Repo()
    _handoff(r)
    rc, out = r.bus("dispatch-handoff", "t1", r.h1, "s", "--pr", "58", BUS_LIVE=r.base, BUS_CLASSIFY_RC=3)
    call = classifies()[-1]
    return rc == 3 and call.startswith(f"classify|{r.base}|") and call.endswith("--stage|review|") and not r.reg(), f"asked at live head, stage review; rc={rc}"


def c_rekey_both():
    ok1, a = c_rekey_known()
    ok2, b = c_pr_keys()
    return ok1 and ok2, f"{a}; {b}"


def c_last_numeric():
    r = Repo()
    _handoff(r)
    (r.state / "rekeyed").write_text(f"t1 {r.h1} 58\nt1 {r.h1} 59\nt1 {r.h1} -\n")
    r.bus("dispatch-handoff", "t1", r.h1, "s", BUS_LIVE=r.h1)
    keys = [l.split()[0] for l in r.reg()]
    return keys == ["topic:t1", "59"], f"record keys={keys}"


def c_bind_early():
    r = Repo()
    (r.d / "ev").mkdir()
    (r.d / "ev/l").write_text(r.h1)
    rc, out = r.bus("dispatch", "12", r.h1, "s")
    res = []
    for n in ("0" * 32, r.nonce(out)):
        (r.d / "v").write_text(f"Fix review: merge {r.h1}\n\nbus-nonce: {n}\n")
        res.append(r.bus("push-verdict", "7", str(r.d / "v"), str(r.d / "ev")))
    ok = "unknown nonce" in res[0][1] and "belongs to pull request #12" in res[1][1] and not r.ref("refs/heads/review/7")
    return ok, f"unminted rc={res[0][0]}, other PR's rc={res[1][0]}, review/7 pushed={bool(r.ref('refs/heads/review/7'))}"


def c_train():
    r = Repo()
    stub = re.search(r"  printf '(#!/bin/bash\\nprintf \"%%s\|\".*?)' \"\$W\" > \"\$W/addstub\"", SRC).group(1)
    r.sh(f"printf '{stub}' {r.d} > {r.d}/add")
    off = r.bus("confirm", "8", r.propose(8, r.h1), HPO_BUS_TRAIN_CMD=f"bash {r.d}/add")[1]
    on = r.bus("confirm", "7", r.propose(7, r.h1), HPO_BUS_TRAIN_CMD=f"bash {r.d}/add", HPO_BUS_TRAIN_STATE=r.d / "train")[1]
    argv = (r.d / "train-argv").read_text()
    ok = "train-add" not in off and "BUS train-add 7 rc=0 ADDED #7" in on and argv.startswith(f"add|7|{r.h1}|")
    return ok, f"state unset adds={'train-add' in off}; set: argv starts add|7|head, line={'ADDED #7' in on}"


def c_hold():
    r = Repo()
    (r.d / "add").write_text("echo ADDED\n")
    res = []
    for content in ("7\n", "8\n", "seven\n"):
        (W() / "hposd/cloud-handoff-hold").write_text(content)
        res.append(r.sh(funcs() + f"train_add 7 'Fix review: merge {r.h1}'", HPO_BUS_TRAIN_STATE=r.d / "t", HPO_BUS_TRAIN_CMD=f"bash {r.d}/add")[1].strip())
    (W() / "hposd/cloud-handoff-hold").unlink()
    ok = "held (cloud-handoff-hold, rc=0)" in res[0] and "rc=0 ADDED" in res[1] and "rc=2" in res[2] and 'cloud_relay.sh" held "$1"' in SRC
    return ok, f"listed/unlisted/malformed -> {[x.split('train-add 7 ')[1] for x in res]}"


# ------------------------------------------------------------------ rows
def u(h):
    return "tools/audit/seat/bus.sh#" + h


row(u("6739e64141"), c_paginate, "autofix_inflight over two JSON pages, a 404 and a 502 reader; count reads")
for _l in ("f1a61dc09d", "053f2b32ef", "0763045a73", "64152e79e2", "7632296124", "6f5be560cb", "6ff7e346fe", "b97e35fcab", "fc943f52d7", "caff42c047", "1e679aac58", "284467e908"):
    noclaim(u(_l), "mutant marker tag")
row(u("04269979e5"), c_registry, "dispatch then dispatch --nonce; registry line format, packet, reviewer-fire closed")
row(u("245db76a22"), c_dispatch_sig, "dispatch with every listed flag; output tail and records")
row(u("02dfab5477"), c_seatgen, "dispatch under a superseded and a current HPO_SEAT_GEN")
row(u("e466aa33d9"), c_fetchhead, "dispatch a head only origin holds, and an unknown sha")
row(u("2a78131891"), c_carry_landing, "dispatch with stubbed PR bodies over a roster at origin/main")
row(u("73c8722ba8"), c_review_gate, "dispatch under three classifier answers; merge_train.py classify with HPO_CLASSIFY")
row(u("166d2064c5"), c_review_carry, "dispatch over a clean range with merge, unreadable and blocked verdict refs")
row(u("8b32b8a2fc"), c_second_reviewer, "second dispatch and --nonce re-record at a merge-verdict head")
row(u("32288dfd21"), c_autofix, "dispatch with stubbed check-runs per job and status, and --force")
row(u("44f0bd7981"), c_packet, "dispatch with the renderer refusing and unavailable")
row(u("f79a556e3b"), c_herestring, "printf|grep -q against a here-string under pipefail")
row(u("e8fe469c60"), c_handoff_header, "dispatch-handoff --pr with gh/classifier stubs; run cloud_relay.sh topic_verdict on the topic: record",
    truth="cloud_relay.sh topic_verdict reads the topic:<topic> records, and dispatch-handoff with a known PR reads the live head through gh and CI through classify --stage review (review_gate)")
row(u("b0f3049c76"), c_handoff_sig, "dispatch-handoff with --model; record and output")
row(u("3bbf393920"), c_rekey_known, "dispatch-handoff with and without a rekeyed line; gh call count")
row(u("9c8fdc3145"), c_row_carries, "merge main plus a delivery row over a handoff head, then review_carry.py; open_pr.sh lines")
row(u("f4efb43bb0"), c_pr_keys, "dispatch-handoff --pr keys the fresh record")
row(u("ac9d54be0b"), c_rekey, "rekey a topic with a record and one without")
row(u("972d19d71b"), c_idempotent, "rekey twice")
row(u("788fb4b9d2"), c_confirm, "propose then confirm; signature and post")
row(u("9cc05e4706"), c_lock, "confirm against a live and a dead lock holder")
row(u("2350644a6b"), c_pidsettle, "confirm against an empty pid file, default polls against 0 polls")
row(u("3e40564976"), c_waitmark, "HPO_BUS_WAIT_MARK written while waiting; self-test sets it")
row(u("59e1d0e665"), c_confirm_locked, "poster stub observes the lock directory")
row(u("030c34dac6"), c_replay_move, "replay a posted confirm with the pre-check cut out; watch verdict/7",
    truth="append_commit answers the existing tip for a same-tree replay (sametree), so verdict/<pr> does not move; post_verdict refuses 'already posted' without the pre-check having prevented any move")
row(u("b619c34744"), c_model, "confirm with and without a dispatched --model")
row(u("237520d358"), c_readback, "confirm with a read-back miss, poster refusal, replay and unreadable read-back")
row(u("0804dfdf29"), c_confirm_post_rc, "confirm_post return codes for merge, blocked and already posted")
row(u("48d08d97b5"), c_watch_once, "watch_once baseline, quiet, event and dead-remote return codes")
row(u("4aebd102d8"), c_watch_lock, "watch --once against a live and a dead lock holder")
row(u("4c6804417b"), c_orphans_sig, "orphans over a fixture of handoff refs, each flag")
row(u("a6b2319d6a"), c_fetch, "orphans after a non-ff rewrite, a deleted ref and a dead remote")
row(u("346591ede2"), c_landed, "ledger.py landed output; single call in bus.sh; handoff_level uses landed()")
row(u("bdd14ef98a"), c_merged, "orphans with a listed merge and with a failing listing")
row(u("d9973b8860"), c_heredoc, "counter after heredoc loop and after piped loop")
row(u("65e7f60ae8"), c_owed, "orphans with and without a body ref; open_pr.sh refusal")
row(u("7dbafaf5b4"), c_name_half, "orphans: exact-name, behind and de-prefixed heads")
row(u("bc616e0e5b"), c_ancestry_half, "orphans with and without --no-ancestry")
row(u("78c308a873"), c_aged, "orphans with young and future-stamped tips")
row(u("89ce2d7321"), c_superseded, "orphans over a change main carries under another commit")
row(u("90c3770668"), c_repair_word, "repair words; branch spellings open_pr.sh assigns",
    truth="open_pr.sh's two spellings are fix/<topic> and fix/<topic>-pr; it never de-prefixes. bus.sh probes four names (exact, -pr, and both de-prefixed)")
row(u("bff298959b"), c_expect, "source expect/ok/bad and call with 0 and 1")
row(u("837ca1c62b"), c_probe_pipe, "echo|grep -q against a here-string with SIGPIPE ignored")
row(u("8a9f7db7ab"), c_hermetic, "throwaway_git_env then git config --list")
row(u("ab51ba49db"), c_rows_comment, "dispatch at a rowless head; expand the fixture's PR list",
    truth="dispatch accepts a head with no row (card C5), and the loop writes rows for 7, 9, 12, 21, 22, 24 and 30-54, not only the six named")
row(u("7802f6045f"), c_poster_stub, "run the poster stub")
row(u("e07344d77c"), c_poster_gate, "run the poster stub behind a gate file")
row(u("dd1d2f284d"), c_packer_stub, "run the packer stub")
row(u("45787eda4c"), c_classifier_stub, "run the classifier stub")
row(u("0b997605dd"), c_red_at, "run the classifier stub with BUS_CLASSIFY_RED_AT")
row(u("cb8dcce005"), c_inherited_stub, "run the inherited-red stub")
row(u("e44064a8a5"), c_posted_stub, "run the read-back stub")
row(u("af07a9ecd5"), c_identities, "approver_key per identity directory")
row(u("c3b0068bc5"), c_home, "source run() over a probe bus.sh; home_rel")
row(u("810e9f3adb"), c_raw, "source raw(), make a commit, look for it in origin",
    truth="raw() only writes the commit object in the seat clone and prints its sha; nothing reaches origin until a caller pushes it")
row(u("767099b1bc"), c_xpin, "count whole-line and substring matches of the pinned line")
row(u("518c137f55"), c_forgeries, "hand-push review/ and verdict/ refs then watch --post")
row(u("7b5b2c8ed6"), c_wrong_key, "signed_by_approver with another key and the approver's")
row(u("5dca483e0c"), c_close, "two open reviewer-fire entries, dispatch at one head")
row(u("87421f9a67"), c_seatgen, "dispatch under a superseded and a current HPO_SEAT_GEN")
row(u("79c6a60eb1"), c_dhid, "dispatch at a merge-verdict head directly and through dhid")
row(u("67e6cf5ede"), c_norow, "dispatch at the rowless base")
row(u("3a78ebdf1b"), c_carry_pair, "dispatch at a merge-only move and at a code commit")
row(u("97c68dcd58"), c_latest_wins, "verdict histories in both orders, a later commit naming another head")
row(u("7490d32ac0"), c_derive, "dispatch without --reviewed-head")
row(u("600f58eee0"), c_empty_carries, "review_carry.py over an empty commit and a code commit")
row(u("d4a0adbba3"), c_handoff_arm, "dispatch-handoff then rekey; open_pr.sh call")
row(u("fc218e6711"), c_live_head, "dispatch-handoff --pr with a live head differing from the handoff")
row(u("7b7acb3f68"), c_rekey_both, "re-key from a rekeyed line and from --pr")
row(u("ef18143b53"), c_last_numeric, "rekeyed with 58, 59 and a non-numeric line")
row(u("aed74b24a1"), c_orphan_base, "orphans with the ht1 refs left and deleted")
row(u("82e605aef7"), c_bind_early, "push-verdict with an unminted and another PR's nonce")
row(u("d62994dd21"), c_train, "confirm with and without HPO_BUS_TRAIN_STATE using the self-test's add stub")
row(u("b22e4c0a58"), c_hold, "train_add with listed, unlisted and malformed hold files")
