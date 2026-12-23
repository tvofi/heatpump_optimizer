"""D5-s5 part_e: units 1-86 of tools/audit/seat/bus.sh.

Every check runs bus.sh (or a function sourced from it) from a throwaway copy of the tools, against throwaway
git repositories, with `gh` and `curl` replaced on PATH and a temporary state directory.
"""
import atexit, functools, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F401,F403

P = "tools/audit/seat/bus.sh"
H0 = "0" * 40
NONCE = "0" * 32


@functools.lru_cache(None)
def base():
    """A temporary directory holding a copy of the tools (so nothing is written into the tree) and the stubs."""
    w = Path(tempfile.mkdtemp(prefix="d5s5e-"))
    atexit.register(shutil.rmtree, w, True)
    r = w / "root"
    shutil.copytree(ROOT / "tools", r / "tools", ignore=shutil.ignore_patterns("__pycache__"), symlinks=True)
    for f in ["tests/throwaway_git.sh", "dev/governance/roles/fixer.md",
              *(f"tests/{p.name}" for g in ("*.py", "*.json") for p in (ROOT / "tests").glob(g))]:
        (r / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, r / f)
    b = w / "bin"
    b.mkdir()
    for n in ("gh", "curl"):
        (b / n).write_text('#!/bin/sh\necho "%s $*" >> "${STUBLOG:-/dev/null}"\nexit 1\n' % n)
        (b / n).chmod(0o755)
    src = (r / P).read_text()
    (w / "lib.sh").write_text(src[: src.rindex("\ncase ${1:-} in\n")])
    stub(w / "poster", 'echo "$1 $2 $3" >> "$W/calls"; [ -z "${POSTER_KILL:-}" ] || kill -9 $PPID; exit 0')
    stub(w / "classify", 'echo "$*" >> "$W/classified"; st=$8\n'
         'case ${CRC:-0} in 0) echo "GREEN $2 pending: none red: none stage: $st ready cause: none reds: none";;\n'
         '1) echo "RED $2 pending: none red: x stage: $st not-ready cause: ${CCAUSE:-red-introduced} reds: x=introduced";;\n'
         '3) echo "WAIT $2 pending: x red: none stage: $st pending cause: checks reds: none";;\n'
         '4) echo "APPROVAL-OWED $2 pending: none red: b stage: $st ready cause: approval reds: b";;\n'
         '*) echo "REFUSE unread";; esac; exit ${CRC:-0}')
    stub(w / "inherited", 'echo "$*" >> "$W/inherited.log"\n'
         'case ${IRC:-0} in 0) echo CLEAR;; 1) echo "INHERITED t / f base=b red-at=c tip=${ITIP:-red}";; '
         '*) echo "UNREAD x";; esac; exit ${IRC:-0}')
    stub(w / "packer", 'while [ $# -gt 0 ]; do case $1 in --head) h=$2;; --out) o=$2;; esac; shift; done\n'
         'mkdir -p "$(dirname "$o")" && printf "# p\\nhead: %s\\n" "$h" > "$o"')
    subprocess.run(["openssl", "genrsa", "-out", str(w / "identity-approver.pem"), "2048"], check=True,
                   capture_output=True)
    return w


def stub(path, body):
    path.write_text("#!/bin/bash\n" + body + "\n")
    path.chmod(0o755)


class Box:
    """One seat checkout with its origin and bus state."""

    def __init__(self):
        w = base()
        self.w = w
        self.d = Path(tempfile.mkdtemp(dir=w))
        self.seat, self.origin, self.s = self.d / "seat", self.d / "origin.git", self.d / "state"
        self.s.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("HPO_", "GIT_", "GH_"))}
        env.update(PATH=f"{w}/bin:{env['PATH']}", HOME=str(self.d), W=str(self.d), STUBLOG=str(self.d / "stublog"),
                   GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t",
                   GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                   HPO_BUS_STATE=str(self.s), HPO_BUS_POSTER=str(w / "poster"), HPO_BUS_REPO="o/r",
                   HPO_IDENTITY_DIR=str(w), HPO_CLASSIFY=f"bash {w}/classify", HPO_BUS_INHERITED=f"bash {w}/inherited",
                   HPO_BUS_PACKER=f"bash {w}/packer", HPO_BUS_POSTED="true", HPO_BUS_CHECKS='echo {"check_runs":[]}',
                   HPO_BUS_LEDGER=str(self.d / "ledger.log"), HPO_STATE_DIR=str(self.d / "hpo"))
        self.env = env
        self.sh(f"git init -q --bare -b main '{self.origin}'; git init -q -b main '{self.seat}'", cwd=self.d)
        self.sh(f"git remote add origin '{self.origin}'; git commit -q --allow-empty -m base; git push -q origin HEAD:main")
        self.base = self.out("git rev-parse HEAD")

    def sh(self, script, cwd=None, **env):
        return subprocess.run(["bash", "-c", script], cwd=cwd or self.seat, env={**self.env, **env},
                              capture_output=True, text=True, timeout=60)

    def out(self, script, **env):
        return self.sh(script, **env).stdout.strip()

    def lib(self, script, pre="", **env):
        """Source every definition of bus.sh, then run <script>."""
        return subprocess.run(["bash", "-c", f"{pre}\n. '{self.w}/lib.sh'\n{script}", str(self.w / "root" / P)],
                              cwd=self.seat, env={**self.env, **env}, capture_output=True, text=True, timeout=60)

    def bus(self, *args, **env):
        r = subprocess.run(["bash", str(self.w / "root" / P), *args], cwd=self.seat, env={**self.env, **env},
                           capture_output=True, text=True, timeout=60)
        r.all = r.stdout + r.stderr
        return r

    def file(self, name, text):
        p = self.d / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return str(p)

    def refs(self, pat="*"):
        return self.out(f"git ls-remote origin 'refs/heads/{pat}'")

    def verdicts(self, pr, *subjects):
        """verdict/<pr> with one commit per subject, oldest first."""
        parent = ""
        for s in subjects:
            parent = "-p " + self.out(f"git commit-tree {parent} \"$(git mktree </dev/null)\" -m 'verdict: #{pr} {s}'")
        self.sh(f"git push -qf origin {parent[3:]}:refs/heads/verdict/{pr}")

    def propose(self, pr, head, nonce=NONCE, extra="", ev=None):
        """A dispatched verdict file and its evidence directory."""
        with open(self.s / "dispatched", "a") as f:
            f.write(f"{pr} {head} rev {nonce} 2026-01-01T00:00:00Z m1\n")
        v = self.file(f"v{pr}-{nonce[:4]}.md", f"Fix review: merge {head}\n\nbus-nonce: {nonce}\n{extra}")
        self.file(f"ev{pr}/run.log", f"measured at {head}\n")
        return v, ev or str(self.d / f"ev{pr}")


@functools.lru_cache(None)
def posted_flow():
    """push-verdict then confirm (which posts) for pull request 7."""
    x = Box()
    v, ev = x.propose(7, x.base)
    a = x.bus("push-verdict", "7", v, ev)
    c = a.stdout.split()[-1]
    b = x.bus("confirm", "7", c)
    return x, a, b


def src():
    return text(P)


def code():
    """bus.sh's code lines, comments and the self-test left out."""
    s = src()
    s = s[: s.index("\nself_test() {")] + s[s.index("\ntopic_ok() {"):]
    return "\n".join(l for l in s.splitlines() if not l.lstrip().startswith("#"))


def fn_body(name):
    s = src()
    i = s.index(f"\n{name}() {{")
    return s[i: s.index("\n}\n", i)]


# ---------------------------------------------------------------- the header
def c_header():
    x = Box()
    no_row = x.bus("dispatch", "7", x.base, "rev")          # the head carries no delivery row
    arrays = re.findall(r"\b(?:arms|topic)=\(\)", code())
    y = Box()
    y.bus("orphans", STUBLOG=str(y.d / "gh.log"))
    gh = (y.d / "gh.log").read_text().split("\n")[0][:30] if (y.d / "gh.log").exists() else ""
    z = Box()
    z.bus("watch", "--once")
    z.sh("git push -q origin HEAD:refs/heads/review/9")
    plain = z.bus("watch", "--once").stdout
    exact = app_comment_carry()
    ok = no_row.returncode != 0 and not arrays and not gh and "BUS un" in plain and not exact
    return ok, (f"dispatch on a head with no delivery row rc={no_row.returncode} printed_nonce={'bus-nonce' in no_row.stdout}; "
                f"arrays in code={arrays}; orphans called '{gh}'; watch without --post printed '{plain.split()[:3]}'; "
                f"app_comment accepts a merge verdict at a non-live head={exact}")


def app_comment_carry():
    """check_pr of app_comment.sh on a merge verdict whose sha is not the live head but carries to it."""
    x = Box()
    a = text("tools/pr/app_comment.sh")
    f = a[a.index("check_pr() {"): a.index("\ncleanup() {")]
    live = "2" * 40
    x.file("r/tools/pr/app_approve.sh", 'echo "CARRY: yes planted"\n')
    r = x.sh('die() { echo "$*"; exit 1; }\n'
             f'gh() {{ echo \'{{"state":"open","head":{{"sha":"{live}"}}}}\'; }}\n'
             f'git() {{ [ "$1" = fetch ] || echo {live}; }}\n_root="{x.d}/r"\n{f}\n'
             f'check_pr o/r 7 {"1" * 40} && echo "CARRIED=$CARRIED"')
    return f"CARRIED={live}" in r.stdout


row(f"{P}#2d02a5f902", c_header, "dispatch a head lacking a delivery row; scan for arrays; run orphans and watch with a logging gh; drive app_comment check_pr",
    truth="dispatch mints a nonce for a head with no delivery row (retired, lines 154-156, 791 ff); the script uses bash arrays "
    "(topic=() in carry_landed, arms=() in orphans); orphans calls `gh pr list` for the merged arm (a REST/GraphQL call with a token) "
    "unless HPO_BUS_MERGED is set; watch prints BUS undispatched/unconfirmed only with --post; app_comment.sh accepts a merge "
    "verdict at a head it carries to, not only at exactly the live head")


def c_rowdir():
    x = Box()
    d = x.d / "c/tools/audit/seat"
    d.mkdir(parents=True)
    shutil.copy(x.w / "root/tools/audit/seat/delivery_row.sh", d)
    shutil.copytree(x.w / "root/tests", x.d / "c/tests")
    (d / "bus.sh").write_text("ROW_DIR=somewhere/else\n")
    r = x.sh(f"bash '{d}/delivery_row.sh' --self-test", PR_BOUND="1")
    last = r.stdout.strip().splitlines()[-1]
    return r.returncode != 0, f"delivery_row.sh --self-test beside a bus.sh with another ROW_DIR: rc={r.returncode} '{last}'"


row(f"{P}#98e38b1073", c_rowdir, "run delivery_row.sh --self-test beside a bus.sh holding a different ROW_DIR",
    truth="delivery_row.sh's self-test never reads bus.sh; the comparison of the two ROW_DIR values is in bus.sh's own self-test (line 2224)")


def c_homerel():
    x = Box()
    r = x.lib(f'home_rel "$HOME/a/b"')
    a = text("tools/pr/app_approve.sh")
    res = 'tok="$HOME/${tok#\\~/}"' in a
    return r.stdout.strip() == "~/a/b" and res, f"home_rel -> {r.stdout.strip()}; app_approve expands ~/ with $HOME={res}"


row(f"{P}#fcc1c97188", c_homerel, "home_rel on a path under HOME; app_approve.sh's ~/ expansion line")


def c_homerel2():
    x = Box()
    a = x.lib('home_rel "$HOME/q"; home_rel /etc/q').stdout.split()
    return a == ["~/q", "/etc/q"], f"inside/outside HOME -> {a}"


row(f"{P}#5eb7385afd", c_homerel2, "home_rel inside and outside HOME")


def c_guard():
    x = Box()
    miss = x.bus("watch", "--once", HPO_BUS_POSTER=str(x.d / "absent"))
    f = x.file("design.md", "note\n")
    r = x.bus("push-design", "g1", f)
    called = (x.d / "calls").exists()
    moved = "design/g1" in x.refs()
    ok = miss.returncode != 0 and "no executable poster" in miss.all and not (moved and not called)
    return ok, f"missing poster rc={miss.returncode}; push-design rc={r.returncode} moved design/g1={moved} poster called={called}"


row(f"{P}#cb3a41b6fb", c_guard, "load with no poster; run push-design with a recording poster",
    truth="the guard refuses at load, but not every ref-moving subcommand posts: push-design and push-design-verdict move "
    "design/<topic> and design-verdict/<topic> and nothing ever posts them through $POSTER")


def c_grammar():
    a = set(re.findall(r"=~ (\^Fix.*?\$) \]\]", fn_body("verdict_sha")))
    b = set(re.findall(r"=~ (\^Fix.*?\$) \]\]", text("tools/pr/app_comment.sh")))
    x = Box()
    r = x.lib("verdict_sha 'Fix review: approve " + H0 + "'; echo $?")
    return a == b and len(a) == 2 and r.stdout.strip() == "1", f"patterns equal={a == b} n={len(a)}; other word rc={r.stdout.strip()}"


row(f"{P}#6a6d598f67", c_grammar, "compare the two regexes with app_comment.sh's; verdict_sha on an off-grammar line")


def c_firstline():
    x = Box()
    r = x.lib(f"verdict_sha 'Fix review: merge {H0}'; verdict_sha $'x\\nFix review: merge {H0}' || echo no")
    return r.stdout.split() == [H0, "no"], f"first line -> sha; second-line grammar -> {r.stdout.split()[-1]}"


row(f"{P}#33c488d3fd", c_firstline, "verdict_sha on a verdict line and on a two-line string")


def c_nonce():
    x = Box()
    f = x.file("v", f"bus-nonce: {'a' * 32}\nbus-nonce: {'b' * 32}\n")
    n = x.file("n", "bus-nonce: zz\n")
    a, b = x.lib(f"verdict_nonce '{f}'").stdout.strip(), x.lib(f"verdict_nonce '{n}'").stdout.strip()
    return a == "a" * 32 and b == "", f"two nonces -> {a[:4]}..; malformed -> '{b}'"


row(f"{P}#028c847a70", c_nonce, "verdict_nonce on two nonces and on a malformed one")


def binding(rec, pr="7"):
    x = Box()
    (x.s / "dispatched").write_text(rec)
    f = x.file("v", f"bus-nonce: {NONCE}\n")
    return x, x.lib(f"dispatch_binding '{f}' {pr} {H0}; echo \" rc=$?\"").stdout.strip()


def c_binding():
    a = binding(f"7 {H0} r {NONCE}\n")[1]
    b = binding(f"8 {H0} r {NONCE}\n")[1]
    return a == "rc=0" and b.startswith("nonce") and b.endswith("rc=1"), f"bound -> {a}; other pr -> '{b[:45]}..' rc=1"


row(f"{P}#35c2ef6679", c_binding, "dispatch_binding with a matching and a foreign record")


def c_topic():
    x, a = binding(f"topic:t {H0} r {NONCE}\n")
    f = x.d / "v"
    x.bus("rekey", "t", "7")
    b = x.lib(f"dispatch_binding '{f}' 7 {H0}; echo rc=$?").stdout.strip()
    return "unknown nonce" in a and b == "rc=0", f"topic record only -> unknown nonce={'unknown nonce' in a}; after rekey -> {b}"


row(f"{P}#f2f8e5e7b4", c_topic, "dispatch_binding before and after rekey of a topic: record")
for u in ("d278fdea3c", "1ca51e9ace", "27e7189670", "aa20c4eb19", "5fa10a84f0", "4bb52d8e92", "45ff0e069b",
          "136ee9989e", "d801668ede", "5336caf7cd", "57fbbee6af", "6a212125e9", "b1e4eeb38c"):
    noclaim(f"{P}#{u}", "mutation anchor label")


@functools.lru_cache(None)
def gate():
    """review_gate's rc and stderr per classify/inherited answer."""
    x = Box()
    res = {}
    for k, env in {"ready": {"CRC": "0"}, "approval": {"CRC": "4"}, "pending": {"CRC": "3"},
                   "pending-green": {"CRC": "3", "IRC": "1", "ITIP": "green"}, "red": {"CRC": "1"},
                   "moved": {"CRC": "1", "CCAUSE": "moved"}, "unread": {"CRC": "2"},
                   "red-unread": {"CRC": "1", "IRC": "2"}}.items():
        (x.d / "inherited.log").unlink(missing_ok=True)
        r = x.lib(f"review_gate 7 {H0}", **env)
        res[k] = (r.returncode, r.stderr, (x.d / "inherited.log").exists())
    return res


def c_gate():
    g = gate()
    rcs = {k: v[0] for k, v in g.items()}
    want = {"ready": 0, "approval": 0, "pending": 3, "pending-green": 3, "red": 5, "moved": 1, "unread": 1}
    return all(rcs[k] == v for k, v in want.items()), "rc " + " ".join(f"{k}={rcs[k]}" for k in want)


row(f"{P}#2a36448a82", c_gate, "review_gate under each classify answer, including pending with an inherited red and a green main tip",
    truth="a pending head (classify rc 3) whose inherited read says INHERITED with tip=green returns 5 with REPAIR-OWED, not PENDING/3")


def c_gatesig():
    g = gate()
    rcs = sorted({v[0] for v in g.values()})
    quiet = g["ready"][1] == "" and g["pending"][1].startswith("bus: PENDING")
    return rcs == [0, 1, 3, 5] and quiet, f"rc set {rcs}; ready silent and pending on stderr={quiet}"


row(f"{P}#75610045a0", c_gatesig, "the set of review_gate return codes and where it prints")


def c_inherited():
    g = gate()
    asked = g["pending"][2] and g["red"][2] and not g["ready"][2]
    unread = "inherited read unread" in g["red-unread"][1] and "CLEAR" not in g["red-unread"][1]
    return asked and unread and "HPO_BUS_INHERITED" in code(), (
        f"asked on pending/red and not ready={asked}; rc 2 reads unread={unread}")


row(f"{P}#715e514c5e", c_inherited, "which classify answers call the inherited-red stub; its rc 2 text")


def c_green():
    rc, err, _ = gate()["pending-green"]
    return rc == 5 and "merge origin/main" in err and "do not re-run" in err, f"rc={rc}, says merge origin/main, not re-run"


row(f"{P}#a73d989a88", c_green, "review_gate on a pending head with INHERITED tip=green")


def c_key():
    x = Box()
    a = x.lib("approver_key; echo $?").stdout.split()
    b = x.lib("approver_key; echo $?", HPO_IDENTITY_DIR=str(x.d)).stdout.split()
    return a == [str(x.w / "identity-approver.pem"), "0"] and b == ["1"], f"present: path rc=0; absent: rc={b}"


row(f"{P}#88213579f4", c_key, "approver_key with and without the key file")


@functools.lru_cache(None)
def signing():
    """signed_by_approver over a commit whose signature is good, over another pr, and re-encoded."""
    x = Box()
    script = (f'T=$(git rev-parse HEAD^{{tree}}); s=$(printf "hpo-bus verdict 7 %s\\n" $T | openssl dgst -sha256 -sign '
              f'"$HPO_IDENTITY_DIR/identity-approver.pem" | openssl base64 -A)\n'
              'g=$(git commit-tree $T -m "$(printf "v\\n\\nbus-signature: %s" "$s")")\n'
              'w=$(git commit-tree $T -m "$(printf "v\\n\\nbus-signature: %s=" "$s")")\n'
              'signed_by_approver 7 $g; echo $?; signed_by_approver 8 $g; echo $?; signed_by_approver 7 $w; echo $?')
    return x.lib(script).stdout.split()


def c_signed():
    r = signing()
    return r[:2] == ["0", "1"], f"right pr rc={r[0]}, other pr rc={r[1]}"


row(f"{P}#2ce1afb877", c_signed, "sign pr+tree with the key; verify for the same and another pr")


def c_canon():
    r = signing()
    return r[2] == "1", f"signature line with one extra '=' rc={r[2]}"


row(f"{P}#148e0719b9", c_canon, "verify a non-canonical re-encoding of a good signature")


def carry_stub(x, rc):
    """ROOT with a carry_audit stub that logs its argv and keeps the body it was handed."""
    x.file("cr/tools/audit/carry_audit.py",
           "import sys,shutil\n"
           f"open({str(x.d / 'argv')!r},'a').write(' '.join(sys.argv[1:])+'\\n')\n"
           "a=sys.argv\n"
           f"if 'landed' in a: shutil.copy(a[a.index('--body')+1], {str(x.d / 'body')!r})\n"
           "if 'land-ops' in a: print('append-carry G t')\n"
           "else: print('CARRY-MISSING G x' if 'landed' in a else 'UNROUTED body one\\nBAD-DEST two')\n"
           f"sys.exit({rc})\n")
    x.file("cr/tools/audit/seat/topic_grammar.py", "print('TOPIC')\n")
    return f'ROOT="{x.d}/cr"'


GHB = 'printf "HEADREF:fix/t\\nline\\n\\n"'


def landed_run(rc, gh=None):
    x = Box()
    pre = carry_stub(x, rc)
    ghp = x.d / "g"
    stub(ghp, gh or GHB)
    r = x.lib(f"{pre}; carry_landed 7; echo rc=$?", HPO_BUS_GH=f"bash {ghp}")
    return x, r


def c_landed():
    a, b = landed_run(1)[1], landed_run(0)[1]
    ok = a.stdout.strip() == "rc=1" and "CARRY-MISSING" in a.stderr and "roster op:" in a.stderr and b.stdout.strip() == "rc=0"
    return ok, f"missing -> {a.stdout.strip()} with lines and roster op on stderr; landed -> {b.stdout.strip()}"


row(f"{P}#3a7f072a1d", c_landed, "carry_landed with a stubbed carry_audit answering 1 and 0")


def c_unread():
    a = landed_run(0, "exit 1")[1]
    b = landed_run(3)[1]
    ok = all(r.stdout.strip() == "rc=0" and "UNREAD" in r.stderr for r in (a, b))
    return ok, f"body unread -> {a.stdout.strip()}, roster unread -> {b.stdout.strip()}, both said UNREAD"


row(f"{P}#49d29b13ea", c_unread, "carry_landed with a failing gh and with carry_audit rc 3")


def c_onecall():
    x, _ = landed_run(0)
    withref = (x.d / "argv").read_text()
    body = (x.d / "body").read_text()
    y, _ = landed_run(0, 'printf "line\\n"')
    none = (y.d / "argv").read_text()
    ok = "--topic TOPIC" in withref and body == "line\n\n" and "--topic" not in none
    return ok, f"HEADREF -> --topic passed; body kept {body!r}; body-only reader -> topic={'--topic' in none}"


row(f"{P}#0f8c1462d8", c_onecall, "carry_landed's argv and body file with a head-ref reader and a body-only reader")


def cg(rc):
    x = Box()
    pre = carry_stub(x, rc)
    f = x.file("v", "x\n")
    return x, x.lib(f"{pre}; carry_gate '{f}'; echo \" rc=$?\"").stdout.strip()


def c_cgate():
    a, b, c = cg(0)[1], cg(1)[1], cg(2)[1]
    ok = a == "rc=0" and b.startswith("2 finding item(s)") and "first: UNROUTED body one" in b and c.endswith("rc=1")
    return ok, f"0 -> {a}; 1 -> '{b[:60]}..'; 2 -> '{c[:40]}..'"


row(f"{P}#a7474f8b69", c_cgate, "carry_gate with carry_audit stubbed to rc 0, 1, 2")


def c_cgate2():
    x = Box()
    f = x.file("v", "Fix review: merge " + H0 + "\n\nRESULT ok\n")
    r = x.lib(f"carry_gate '{f}'; echo rc=$?")  # no roster exists anywhere in this repository
    argv = cg(0)[0]
    a = (argv.d / "argv").read_text()
    nofetch = "fetch" not in re.search(r"\ndef load_dests\(.*?\n\n\n", text("tools/audit/carry_audit.py"), re.S)[0]
    ok = r.stdout.strip() == "rc=0" and "--roster-ref origin/main check --body /dev/null" in a and nofetch
    return ok, f"no finding item, no roster -> {r.stdout.strip()}; reads at origin/main; no fetch in load_dests={nofetch}"


row(f"{P}#cfe220360d", c_cgate2, "carry_gate on an item-free verdict in a repo with no roster; its argv; load_dests")


def c_collide():
    x = Box()
    a = x.lib("printf 'a\\nA/x\\n' | case_collision_names; echo \" rc=$?\"").stdout
    b = x.lib("printf 'a\\nb/x\\n' | case_collision_names; echo \" rc=$?\"").stdout.strip()
    ok = a.split("\n")[0] in ("A and a", "a and A") and "rc=0" in a and b == "rc=1"
    return ok, f"{a.strip()!r}; distinct -> {b}"


row(f"{P}#52590e9a20", c_collide, "case_collision_names on file a against dir A/x and on distinct names")


def c_stdin():
    x = Box()
    f = x.file("l", "H\nh\n")
    a = x.lib(f"case_collision_names < '{f}'").stdout.strip()
    return a in ("H and h", "h and H"), f"two stdin lines -> {a}"


row(f"{P}#b307b14439", c_stdin, "case_collision_names fed on stdin")


def c_dir():
    x = Box()
    x.file("dd/HEAD", "1")
    x.file("dd/head", "2")
    a = x.lib(f"case_collision '{x.d}/dd'").stdout.strip()
    return " and " in a, f"directory argument -> {a}"


row(f"{P}#19667f6c48", c_dir, "case_collision on a directory")


def c_pushv():
    x, a, _ = posted_flow()
    ok = a.returncode == 0 and a.stdout.startswith("review/7 ") and "review/7" in x.refs()
    return ok, f"push-verdict rc={a.returncode} '{a.stdout.split()[0]}'"


row(f"{P}#9fb1935d32", c_pushv, "push-verdict with a dispatched verdict and evidence")


def c_early():
    x = Box()
    v, ev = x.propose(7, x.base)
    (x.s / "dispatched").write_text("")
    r = x.bus("push-verdict", "7", v, ev)
    return r.returncode != 0 and "unknown nonce" in r.all and not x.refs("review/*"), f"rc={r.returncode}, no review ref"


row(f"{P}#8d0e1a0603", c_early, "push-verdict with a nonce no dispatch minted")


def c_postline():
    x = Box()
    v, ev = x.propose(7, x.base, extra=f"see {x.d}/secret\n")
    r = x.bus("push-verdict", "7", v, ev)
    y = Box()
    v, ev = y.propose(7, y.base, extra="- [ ] finding\n")
    gatecall = fn_body("push_verdict").index("carry_gate") < fn_body("push_verdict").index("append_commit")
    ok = r.returncode != 0 and "its post would refuse" in r.all and not x.refs("review/*") and gatecall
    return ok, f"home path line rc={r.returncode}, no ref; carry_gate precedes append_commit={gatecall}"


row(f"{P}#7e9a8917d9", c_postline, "push-verdict with a home-path line; order of carry_gate and the push")


def c_survivor():
    x = Box()
    v, ev = x.propose(7, x.base)
    Path(v).write_text(f"Fix review: blocked {x.base} mutation-vacuous: x\n\nbus-nonce: {NONCE}\n")
    x.file("ev7/m.log", "SURVIVED a.py:3 OP  x = 1\n")
    r = x.bus("push-verdict", "7", v, ev)
    Path(v).write_text(Path(v).read_text() + "a.py:3\n")
    r2 = x.bus("push-verdict", "7", v, ev)
    ok = r.returncode != 0 and "UNLISTED a.py:3" in r.all and "UNLISTED" not in r2.all
    return ok, f"omitted survivor rc={r.returncode} UNLISTED; listed -> rc={r2.returncode}"


row(f"{P}#2d292bbdb5", c_survivor, "push-verdict of a mutation-vacuous block omitting then listing a survivor")


def c_index():
    x = Box()
    x.file("excl", "*.log\n")
    x.sh(f"git config core.excludesFile '{x.d}/excl'")
    v, ev = x.propose(7, x.base)
    before = x.out("git status --porcelain; git ls-files -s; git rev-parse HEAD")
    r = x.bus("push-verdict", "7", v, ev)
    after = x.out("git status --porcelain; git ls-files -s; git rev-parse HEAD")
    names = x.out(f"git ls-tree -r --name-only {r.stdout.split()[-1]}").split()
    return before == after and "evidence/run.log" in names, f"caller unchanged={before == after}; tree={names}"


row(f"{P}#1ed5baac2e", c_index, "push-verdict with a global exclude on *.log; compare the caller's index and HEAD")


@functools.lru_cache(None)
def adopted():
    """adopt-from-main on a fork review commit, from a copy whose HEAD is the given main, with outside.py stubbed."""
    res = {}
    x = Box()
    m = x.d / "mainroot"
    shutil.copytree(x.w / "root", m, symlinks=True)
    (m / "tools/pr/outside.py").write_text("print('ok')\n")
    x.sh(f"git init -q -b main . && git fetch -q '{x.seat}' main && git reset -q --soft FETCH_HEAD && "
         "git add tools/pr/outside.py && git commit -q -m m", cwd=m)
    msha = x.sh("git rev-parse HEAD", cwd=m).stdout.strip()
    x.sh(f"git fetch -q '{m}' main")
    head = x.out("echo c > f && git add f && git commit -q -m head && git rev-parse HEAD")
    fork = x.d / "gh/u/fork.git"
    x.sh(f"git init -q --bare '{fork}'")

    def review(extra_name=None):
        d = x.d / "forkwork"
        shutil.rmtree(d, True)
        x.file("forkwork/VERDICT.md", f"Fix review: merge {head}\n\nRESULT ok\n")
        x.file("forkwork/ev/run.log", f"measured at {head}\n")
        if extra_name:
            x.file("forkwork/" + extra_name, "x\n")
        x.sh(f"git init -q . && git add -A && git commit -q -m r && git push -qf '{fork}' HEAD:refs/heads/r", cwd=d)
        return x.sh("git rev-parse HEAD", cwd=d).stdout.strip()

    import json
    pull = x.file("pull.json", json.dumps({"head": {"sha": head, "repo": {"full_name": "u/fork"}},
                                           "user": {"login": "out", "id": 5}, "title": "t", "body": "LIVE BODY"}))
    ghp = x.d / "gh.sh"
    stub(ghp, f'case $2 in */pulls/7) cat "{pull}";; *) cat "{x.d}/comment.json";; esac')
    stub(x.d / "lint", 'echo "$*" > "$W/lint.args"; cp "$2" "$W/lint.body"')
    stub(x.d / "audit", 'echo "$*" > "$W/audit.args"')

    def run(c):
        x.file("comment.json", json.dumps({"body": f"Fix review: merge {head}\nreview-commit: {c}\n"}))
        r = subprocess.run(["bash", str(m / P), "adopt-from-main", "7", "9", msha], cwd=x.seat, capture_output=True,
                           text=True, timeout=60, env={**x.env, "HPO_BUS_GH": f"bash {ghp}",
                                                       "HPO_BUS_GITHUB": str(x.d / "gh"),
                                                       "HPO_BUS_BODYLINT": f"bash {x.d}/lint",
                                                       "HPO_BUS_CARRYAUDIT": f"bash {x.d}/audit"})
        return r.returncode, r.stdout + r.stderr

    res["extra"] = run(review("other.txt"))
    res["good"] = run(review())
    res["disp"] = (x.s / "dispatched").read_text() if (x.s / "dispatched").exists() else ""
    res["lint"] = (x.d / "lint.body").read_text() if (x.d / "lint.body").exists() else ""
    res["audit"] = (x.d / "audit.args").read_text() if (x.d / "audit.args").exists() else ""
    res["msha"] = msha
    bad = x.bus("adopt-from-main", "7", "9", H0)
    res["notmain"] = bad.all
    res["refs"] = x.refs("review/*")
    return res


def c_parent():
    a = adopted()
    f = fn_body("append_commit")
    order = f.index("git ls-remote") < f.index("git fetch")
    nohead = not re.search(r"rev-parse[^\n]*FETCH_HEAD", code())
    plumb = "ls-tree -r -l" in fn_body("adopt_from_main") and "cat-file blob" in fn_body("adopt_from_main") \
        and "checkout" not in re.sub(r'die "[^"]*"', "", fn_body("adopt_from_main"))
    main = "is not main's copy" in a["notmain"] and a["good"][0] == 0
    return order and nohead and plumb and main, (
        f"tip read before fetch={order}; FETCH_HEAD never parsed={nohead}; adopt-from-main refuses another tree={main}; "
        f"review commit read by ls-tree/cat-file only={plumb}")


row(f"{P}#13f8139842", c_parent, "order of ls-remote and fetch in append_commit; adopt-from-main run from a matching and a foreign tree")


def c_adoptsig():
    a = adopted()
    b = fn_body("adopt")
    ok = 'local pr=${1:-} cid=${2:-}' in b and "review/7" in a["refs"]
    x = Box()
    r = x.bus("adopt", "7", "x")
    return ok and "comment id" in r.all, f"adopt 7 x -> '{r.all.strip()[:50]}'"


row(f"{P}#1bb254fbd9", c_adoptsig, "adopt with a non-numeric comment id")


def c_jsonfield():
    x = Box()
    f = x.file("j", '{"a":{"b":"s","n":3}}')
    r = x.lib(f"for k in a.b a.n a.z z.q; do echo \"[$(json_field '{f}' $k)]\"; done").stdout.split()
    return r == ["[s]", "[3]", "[]", "[]"], f"string, number, missing, missing -> {r}"


row(f"{P}#ae575f6b4a", c_jsonfield, "json_field on a string, a number and two missing keys")


def c_asmain():
    a = adopted()
    ok = a["good"][0] == 0 and "is not main's copy" in a["notmain"]
    return ok, f"matching tree rc={a['good'][0]}; foreign sha refused={'main' in a['notmain']}"


row(f"{P}#5511288d72", c_asmain, "adopt-from-main from the tree at the sha and with another sha")


def c_trapnow():
    x = Box()
    r = x.sh("f() { local t=aa; trap \"echo '$t'\" EXIT; t=bb; }; (f)")
    ok = r.stdout.strip() == "aa" and "trap \"rm -rf '$t'\" EXIT" in code()
    return ok, f"a double-quoted trap expands at set time -> {r.stdout.strip()}"


row(f"{P}#6026e14299", c_trapnow, "run the same trap quoting with the variable changed afterwards")


def c_fork():
    f = fn_body("adopt_from_main")
    x = Box()
    pat = re.search(r"\[\[ \$full =~ (\S+) \]\]", f)[1]
    r = x.sh(f"p='{pat}'; for full in 'u/fork' 'u/fork;x' '$(x)/y' 'a/b/c'; do [[ $full =~ $p ]] && echo y || echo n; done")
    ok = r.stdout.split() == ["y", "n", "n", "n"] and "head.repo.full_name" in f and "eval" not in f
    return ok, f"name pattern accepts owner/name only -> {r.stdout.split()}; source is pulls head.repo.full_name"


row(f"{P}#f4b69a9d36", c_fork, "the fork-name pattern on four names")


def c_plumb():
    a = adopted()
    f = fn_body("adopt_from_main")
    caps = "5242880" in f and '"$cnt" -le 400' in f and "100644" in f
    ok = a["extra"][0] != 0 and "VERDICT.md and ev/ and nothing else" in a["extra"][1] and a["good"][0] == 0 and caps
    return ok, f"extra file refused rc={a['extra'][0]}; plain commit rc={a['good'][0]}; size and count caps present={caps}"


row(f"{P}#310835c316", c_plumb, "adopt a review commit with an extra file and a clean one")


def c_meta():
    x = Box()
    x.file("seat/q", "abc\n")
    r = x.out("git add q; git commit -q -m q; line=$(git ls-tree -r -l HEAD); meta=${line%%$'\\t'*}; set -- $meta; echo $1 $2 ${#3} $4")
    return r == "100644 blob 40 4", f"set -- meta -> mode type sha-len size = {r}"


row(f"{P}#4da63341af", c_meta, "split an ls-tree -l line as the loop does")


def c_live():
    a = adopted()
    ok = a["lint"].strip() == "LIVE BODY" and f"--roster-ref {a['msha']} check --body" in a["audit"]
    return ok, f"lint got body '{a['lint'].strip()}'; carry audit at main sha={a['msha'] in a['audit']}"


row(f"{P}#703e9d1c7e", c_live, "what the stubbed linter and carry audit received in an adoption")


def c_record():
    d = adopted()["disp"].split()
    ok = len(d) == 6 and d[2] == "outside:out"
    return ok, f"dispatched record reviewer={d[2] if len(d) > 2 else None}, model={d[-1] if d else None}"


row(f"{P}#8ef10f0e33", c_record, "the dispatch record an adoption writes")


@functools.lru_cache(None)
def appended():
    x = Box()
    t = x.out("git mktree </dev/null")
    a = x.lib(f"append_commit review 7 {t} m1")
    before = x.refs("review/7")
    b = x.lib(f"append_commit review 7 {t} m2")
    after = x.refs("review/7")
    t2 = x.out("printf '100644 blob %s\\tf\\n' $(echo z | git hash-object -w --stdin) | git mktree")
    x.lib(f"append_commit review 7 {t2} m3")
    parents = x.out("git fetch -q origin review/7; git log --format=%s FETCH_HEAD").split()
    return a.stdout.strip(), b.stdout.strip(), before == after, parents


def c_append():
    a, _, _, parents = appended()
    ok = a.startswith("review/7 ") and parents == ["m3", "m1"]
    return ok, f"printed '{a.split()[0]}'; history {parents}"


row(f"{P}#9e59a5d78c", c_append, "append_commit twice with different trees; read the ref's history")


def c_fetchstays():
    x = Box()
    r = x.sh(f"git commit-tree $(git mktree </dev/null) -p {'1' * 40} -m x")
    f = fn_body("append_commit")
    ok = r.returncode == 128 and "not a valid object" in r.stderr and f.index("git fetch") < f.index("git commit-tree")
    return ok, f"commit-tree on an absent parent rc={r.returncode} 'not a valid object'={'not a valid object' in r.stderr}"


row(f"{P}#5941781dea", c_fetchstays, "git commit-tree with an unreadable parent; fetch precedes commit-tree")


def c_sametree():
    a, b, same, _ = appended()
    signs = "-sign " in fn_body("post_verdict")
    return same and a == b and signs, f"same tree: ref unmoved={same}, tip answered={a == b}; post_verdict signs={signs}"


row(f"{P}#4c25201f3f", c_sametree, "append_commit of the same tree twice; look for a signing call in post_verdict",
    truth="the no-op behaviour holds, but post_verdict signs nothing: it only verifies; `<pr> <tree>` is signed in confirm_locked")


def c_parentvar():
    f = fn_body("append_commit")
    sets = re.findall(r"\bparent=(\"[^\"]*\")", f)
    return sets == ['""', '"-p $tip"'], f"assignments to parent: {sets}"


row(f"{P}#67b72b875b", c_parentvar, "every assignment to $parent in append_commit")


def c_buffer():
    f = fn_body("append_commit")
    m = re.search(r"http\.postBuffer=(\d+) push", f)
    return bool(m) and int(m[1]) > 30 * 1024 * 1024, f"push passes http.postBuffer={m and m[1]} bytes"


row(f"{P}#e98d3e9e0c", c_buffer, "the postBuffer value on the push line, against a 30 MB pack")


def c_snapshot():
    x = Box()
    for r in ("handoff/a", "handoff-body/a", "review/1", "verdict/1", "design/g", "design-verdict/g"):
        x.sh(f"git push -q origin HEAD:refs/heads/{r}")
    names = [l.split()[0] for l in x.lib("snapshot").stdout.splitlines()]
    return "design/g" in names, f"6 bus refs pushed, snapshot lists {names}"


row(f"{P}#959b33e06f", c_snapshot, "snapshot against a remote holding all six ref families",
    truth="only handoff, handoff-body, review and verdict are listed; design/ and design-verdict/ refs are left out")


def c_kind():
    x = Box()
    r = x.lib("kind_of handoff-body/t; kind_of review/3; kind_of main").stdout.split("\n")
    return r[:3] == ["body t", "review 3", ""], f"-> {r[:2]}, other ref prints nothing"


row(f"{P}#4291a1e9eb", c_kind, "kind_of on two bus refs and on main")


def c_unpack():
    x, _, _ = posted_flow()
    r = x.lib('unpack review 7; echo "$c|${d##*/}|${first%% 0*}|${#hsha}"')
    c, d, first, n = r.stdout.strip().split("|")
    bad = x.lib("unpack review 99; echo rc=$?").stdout
    ok = c == d and first.startswith("Fix review: merge") and n == "40" and "BUS refused" in bad and "rc=1" in bad
    return ok, f"sets c,d,first,hsha(len {n}); missing ref -> BUS refused rc=1"


row(f"{P}#e6229b5dfc", c_unpack, "unpack a pushed review ref and a missing one")


def c_tarnames():
    x = Box()
    r = x.lib('b=$(echo x | git hash-object -w --stdin)\n'
              'e=$(printf "100644 blob $b\\tHEAD.txt\\n100644 blob $b\\thead.txt\\n" | git mktree)\n'
              't=$(printf "040000 tree $e\\tevidence\\n" | git mktree)\n'
              'git push -q origin $(git commit-tree $t -m x):refs/heads/review/5; unpack review 5')
    listed = 'git ls-tree -r --name-only "$c" -- evidence' in fn_body("unpack")
    return "collide case-insensitively" in r.stdout and listed, f"'{r.stdout.strip()[-60:]}'; names read from the commit={listed}"


row(f"{P}#cf4e1187d7", c_tarnames, "unpack a commit holding HEAD.txt and head.txt")


def c_dto():
    x = Box()
    x.file("dv/VERDICT.md", f"bus-nonce: {NONCE}\n")
    (x.s / "dispatched").write_text(f"7 {H0} sess1 {NONCE}\n")
    r = x.lib(f'pr=7 c=C d="{x.d}/dv" hsha={H0}; dispatched_to; echo "$? $thread"; hsha={"1" * 40}; dispatched_to; echo " $?"')
    ok = r.stdout.startswith("0 sess1") and "BUS undispatched 7 C" in r.stdout and r.stdout.strip().endswith("1")
    return ok, "match -> rc 0 thread=sess1; other head -> BUS undispatched rc 1"


row(f"{P}#f64a41e6ec", c_dto, "dispatched_to with and without a matching record")


def c_status():
    x, _, _ = posted_flow()
    a = x.lib("review_status 7; echo rc=$?").stdout
    (x.s / "dispatched").write_text("")
    b = x.lib("review_status 7; echo rc=$?").stdout
    c = x.lib("review_status 99; echo rc=$?").stdout
    ok = all(f"BUS {w}" in o and "rc=1" in o for w, o in (("unconfirmed", a), ("undispatched", b), ("refused", c)))
    return ok, "unconfirmed, undispatched, refused each rc=1"


row(f"{P}#a6eed26053", c_status, "review_status in its three outcomes")


def carry(crc, live="2" * 40, gh=None):
    x = Box()
    x.file("cr/tools/audit/seat/review_carry.py", f"import sys; sys.exit({crc})\n")
    stub(x.d / "g", gh or f"echo {live}")
    r = x.lib(f'ROOT="{x.d}/cr"; git() {{ return 0; }}; carry_head 7 {"1" * 40}; echo " $?"', HPO_BUS_GH=f"bash {x.d}/g")
    h, rc = r.stdout.split()
    return h[0], rc


@functools.lru_cache(None)
def carries():
    return {"carry": carry(0), "fresh": carry(1), "undecided": carry(2), "unread": carry(0, gh="exit 1")}


def c_carry():
    c = carries()
    ok = c["carry"] == ("2", "0") and all(c[k] == ("1", "1") for k in ("fresh", "undecided", "unread"))
    return ok, f"(head digit, rc): {c}"


row(f"{P}#60c615191f", c_carry, "carry_head under review_carry rc 0, 1, 2 and an unreadable live head")


def c_carrysig():
    c = carries()
    same = carry(0, live="1" * 40)
    return c["carry"] == ("2", "0") and same == ("1", "1"), f"moved+carry {c['carry']}; unmoved {same}"


row(f"{P}#d29fd2fee3", c_carrysig, "carry_head with a moved and an unmoved head")


@functools.lru_cache(None)
def postv():
    """post on the confirmed verdict again, and with a red classify on a second verdict."""
    x, _, b = posted_flow()
    again = x.bus("post", "7")
    y = Box()
    v, ev = y.propose(8, y.base)
    c = y.bus("push-verdict", "8", v, ev).stdout.split()[-1]
    red = y.bus("confirm", "8", c, CRC="1")
    return b, again, red


def c_postsig():
    b, again, red = postv()
    n = [l for l in b.stdout.splitlines() if re.match(r"BUS (posted|refused|unsigned) ", l)]
    ok = len(n) == 1 and b.returncode == 0 and again.returncode != 0 and "already posted" in again.stdout
    return ok, f"first: {len(n)} status line rc={b.returncode}; second rc={again.returncode} already posted"


row(f"{P}#d99569eb2b", c_postsig, "confirm (posts) then post again")


def c_replay():
    x, _, _ = posted_flow()
    tip = x.refs("verdict/7").split()[0]
    n = x.out(f"git fetch -q origin verdict/7; git commit-tree {tip}^{{tree}} -p {tip} -m \"$(git log -1 --format=%B {tip})\" -m again")
    x.sh(f"git push -q origin {n}:refs/heads/verdict/7")
    r = x.bus("post", "7")
    _, _, red = postv()
    ok = "replay" in r.stdout and "is not ready: red-introduced" in red.stdout
    return ok, f"re-committed tree -> replay refused={'replay' in r.stdout}; red head -> refused naming cause={'red-introduced' in red.stdout}"


row(f"{P}#d552407062", c_replay, "re-commit a posted tree and post; confirm a merge verdict on a red head")


def c_killed():
    x = Box()
    v, ev = x.propose(7, x.base)
    c = x.bus("push-verdict", "7", v, ev).stdout.split()[-1]
    x.bus("confirm", "7", c, POSTER_KILL="1")
    r = x.bus("post", "7")
    y = Box()
    v, ev = y.propose(7, y.base)
    c = y.bus("push-verdict", "7", v, ev).stdout.split()[-1]
    stub(y.d / "no", "exit 1")
    y.bus("confirm", "7", c, HPO_BUS_POSTER=str(y.d / "no"))
    left = (y.s / "posted").read_text()
    ok = "already posted" in r.stdout and left == ""
    return ok, f"killed mid-post -> '{r.stdout.strip()[-14:]}'; refused post leaves record {left!r}"


row(f"{P}#c21dc8c3cc", c_killed, "kill bus.sh inside the poster, and refuse a post")


def c_carried():
    x = Box()
    v, ev = x.propose(7, x.base)
    c = x.bus("push-verdict", "7", v, ev).stdout.split()[-1]
    live = x.out("git commit -q --allow-empty -m l; git push -q origin HEAD:main; git rev-parse HEAD")
    (x.w / "root/tools/audit/seat/review_carry.py").rename(x.d / "rc.orig")
    (x.w / "root/tools/audit/seat/review_carry.py").write_text("")
    try:
        stub(x.d / "g", f"echo {live}")
        r = x.bus("confirm", "7", c, HPO_BUS_GH=f"bash {x.d}/g")
    finally:
        shutil.move(x.d / "rc.orig", x.w / "root/tools/audit/seat/review_carry.py")
    f = (x.s / "carried").read_text().split() if (x.s / "carried").exists() else []
    t = text("tools/audit/seat/orchestrator_tick.py")
    reads = 'os.path.join(self.bus_state, "carried")' in t and "CARRIED: #{n}" in t
    ok = len(f) == 4 and f[:3] == ["7", x.base, live] and f[3].endswith("Z") and reads
    return ok, f"carried record fields={len(f)} (pr, verdict head, carried head, utc); tick reads it={reads}; rc={r.returncode}"


row(f"{P}#4956e13543", c_carried, "confirm a verdict whose live head carries; read $S/carried and the tick's reader")


def train(state=True, cmd_rc=0, hold=None, env_state=None):
    x = Box()
    (x.d / "hpo").mkdir()
    if hold is not None:
        x.file("hpo/cloud-handoff-hold", hold)
    stub(x.d / "tr", f'echo "$@" > "$W/targv"; echo line1; echo last-line; exit {cmd_rc}')
    env = {"HPO_BUS_TRAIN_CMD": f"bash {x.d}/tr", "HPO_BUS_TRAIN_MANDATE": "M1"}
    if state:
        env["HPO_BUS_TRAIN_STATE"] = str(x.d / "ts")
    r = x.lib(f"train_add 7 'Fix review: merge {H0}'; echo rc=$?", **env)
    argv = (x.d / "targv").read_text() if (x.d / "targv").exists() else ""
    log = (x.s / "train-add.log").read_text() if (x.s / "train-add.log").exists() else ""
    return r.stdout, argv, log


def c_trainevent():
    on, argv, log = train()
    off = train(state=False)
    fail = train(cmd_rc=3)[0]
    post = fn_body("post_verdict").rstrip().endswith('train_add "$pr" "$first"')
    ok = (argv.startswith(f"add 7 {H0}") and "--mandate M1 --auto" in argv and "line1" in log and off[1] == ""
          and "rc=3" in fail and "rc=0" in fail.splitlines()[-1] and post
          and 'sub.add_parser("sweep"' in text("tools/audit/seat/merge_train.py"))
    return ok, f"argv '{argv.strip()[-40:]}'; off without state={off[1] == ''}; failing add leaves rc 0={'rc=0' in fail}"


row(f"{P}#95b588fea7", c_trainevent, "train_add with the command stubbed: on, off, failing")


def c_trainsig():
    on = train()[0].splitlines()
    x = Box()
    blocked = x.lib(f"train_add 7 'Fix review: blocked {H0} c: w'", HPO_BUS_TRAIN_STATE="s").stdout
    return on[0] == "BUS train-add 7 rc=0 last-line" and blocked == "", f"merge -> '{on[0]}'; blocked -> '{blocked}'"


row(f"{P}#fbb4d50c9c", c_trainsig, "train_add on a merge and a blocked first line")


def c_hold():
    a, b, c = train(hold="7\n"), train(hold="seven\n"), train(hold="# n\n8\n")
    ok = "held (cloud-handoff-hold, rc=0)" in a[0] and "rc=2" in b[0] and a[1] == b[1] == "" and c[1] != ""
    others = [p.name for p in (ROOT / "tools/audit/seat").glob("*.sh")
              if p.name != "cloud_relay.sh" and re.search(r"\$\{?HPO_STATE_DIR[^\n]*cloud-handoff-hold", p.read_text())]
    return ok and not others, f"listed held rc=0; malformed held rc=2; other pr added; other shell readers={others}"


row(f"{P}#edb107772c", c_hold, "train_add with a listed, a malformed and an unrelated hold file")


@functools.lru_cache(None)
def history():
    x = Box()
    a, b, c = "a" * 40, "b" * 40, "c" * 40
    x.verdicts(7, f"Fix review: blocked {a} contract: x", f"Fix review: blocked {a} contract: y",
               f"Fix review: merge {b}", f"Fix review: blocked {c} proof: z")
    return x, a, b, c


def c_log():
    x = history()[0]
    r = x.lib("verdict_log 7").stdout.split("\n")
    none = x.lib("verdict_log 8; echo rc=$?").stdout
    bad = x.lib("verdict_log 7; echo rc=$?", HPO_BUS_REMOTE=str(x.d / "nowhere")).stdout
    ok = "proof" in r[0] and "contract: x" in r[3] and none == "rc=0\n" and "rc=1" in bad
    return ok, "newest first; no ref -> empty rc 0; bad remote -> rc 1"


row(f"{P}#425fcda0fd", c_log, "verdict_log on a four-commit ref, a missing ref, a bad remote")


def c_rounds():
    x = history()[0]
    r = x.lib("blocked_rounds 7; blocked_rounds 8").stdout.split()
    return r == ["2", "0"], f"two blocks at one head + one at another -> {r[0]}; none -> {r[1]}"


row(f"{P}#bd2d22acab", c_rounds, "blocked_rounds with a re-post at one head")


def c_at():
    x, a, b, c = history()
    r = x.lib(f'echo "[$(verdict_at 7 {a})][$(verdict_at 7 {b})][$(verdict_at 7 {"d" * 40})]"').stdout.strip()
    return r == "[blocked][merge][]", f"-> {r}"


row(f"{P}#dd654d1cb4", c_at, "verdict_at for a blocked, a merged and an unnamed sha")


def c_lastmerge():
    x, a, b, c = history()
    r = x.lib('echo "[$(last_merge_verdict 7)][$(last_merge_verdict 8)]"').stdout.strip()
    return r == f"[{b}][]", f"-> the merge sha, then empty: {r == f'[{b}][]'}"


row(f"{P}#4a666c2165", c_lastmerge, "last_merge_verdict with a later blocked verdict and with no ref")


def rounds(subjects, past="", body="no note", n=7):
    x = Box()
    x.verdicts(n, *subjects)
    stub(x.d / "g", f'echo "$*" >> "$W/ghlog"; printf "%b" "{body}"')
    r = x.lib(f"three_rounds {n} '{past}'; echo \" rc=$?\"", HPO_BUS_GH=f"bash {x.d}/g")
    return r.stdout.strip().rsplit("rc=", 1)[1], (x.d / "ghlog").exists()


def blk(n, cls="proof"):
    return [f"Fix review: blocked {str(i) * 40} {cls}: w" for i in range(1, n + 1)]


def c_three():
    mech = re.search(r'MECHANICAL_CLASSES="([^"]*)"', src())[1].split()
    para = re.search(r"\n\*\*Never for a mechanical-only gap\*\*.*?(?:\n\n|\Z)", text("dev/governance/roles/fixer.md"), re.S)[0]
    doc = set(re.findall(r"`([a-z][a-z-]*)`", para))
    crr = rounds(blk(3, "class-ratchet-red"))[0]
    a, b, c, d = rounds(blk(2))[0], rounds(blk(3))[0], rounds(blk(3), body="## Re-cut\\n")[0], rounds(blk(4), body="## Re-cut\\n")[0]
    e = rounds(blk(4), past="why")[0]
    seq = (a, b, c, d, e) == ("0", "1", "0", "1", "0")
    return seq and set(mech) == doc, (
        f"2/3/3+note/4+note/past rc={a}{b}{c}{d}{e}; fixer.md minus MECHANICAL_CLASSES={sorted(doc - set(mech))}; "
        f"third round after class-ratchet-red rc={crr}")


row(f"{P}#cb1e23b643", c_three, "three_rounds at 2,3,4 rounds; diff MECHANICAL_CLASSES against fixer.md's paragraph",
    truth="MECHANICAL_CLASSES is not the set fixer.md lists: the paragraph also names class-ratchet-red, which three_rounds "
    "refuses; the round rules themselves behave as said")


def c_mech():
    x = Box()
    x.verdicts(7, *blk(1, "proof"), f"Fix review: blocked {'9' * 40} ci-red: w")
    x.verdicts(8, *blk(1, "ci-red"), f"Fix review: blocked {'9' * 40} proof: w")
    r = x.lib("mechanical_block 7; echo $?; mechanical_block 8; echo $?; mechanical_block 9; echo $?").stdout.split()
    return r == ["0", "1", "1"], f"latest mechanical, latest judgement, no ref -> {r}"


row(f"{P}#2a86107db2", c_mech, "mechanical_block on latest-mechanical, latest-judgement and no ref")


AX = "class-open: axis d12 unenumerated (e.g. x)"


def axis(subjects):
    x = Box()
    x.verdicts(7, *subjects)
    return x.lib("axis_repeat 7; echo $?").stdout.strip()


@functools.lru_cache(None)
def axes():
    a, b = "a" * 40, "b" * 40
    ax = lambda h: f"Fix review: blocked {h} {AX}"
    return {"two-heads": axis([ax(a), ax(b)]), "one-head": axis([ax(a), ax(a)]),
            "latest-other": axis([ax(a), ax(b), f"Fix review: blocked {'c' * 40} proof: w"])}


def c_axis2():
    r = axes()
    two = rounds([f"Fix review: blocked {h * 40} {AX}" for h in "ab"])[0]
    return r["two-heads"] == "0" and two == "1", f"same axis at two heads -> axis_repeat rc {r['two-heads']}, dispatch refused rc {two} after 2 rounds"


row(f"{P}#c8fc09b2e1", c_axis2, "two blocks on one axis: axis_repeat and three_rounds")


def c_axissig():
    r = axes()
    return r["two-heads"] == "0" and r["one-head"] == "1", f"{r}"


row(f"{P}#1f06519382", c_axissig, "axis_repeat at two heads and at one head")


def c_axislast():
    r = axes()
    return r["latest-other"] == "1", f"latest block not an axis block -> rc {r['latest-other']}"


row(f"{P}#6c233f8518", c_axislast, "axis_repeat when the latest block is of another class")


def c_threesig():
    a, b = rounds(blk(1))[0], rounds(blk(3))[0]
    x = Box()
    x.verdicts(7, *blk(3))
    why = x.lib("three_rounds 7 ''").stdout
    return (a, b) == ("0", "1") and "Re-cut" in why, f"1 round rc={a}; 3 rounds rc={b} with reason text"


row(f"{P}#c37273b354", c_threesig, "three_rounds return codes and message")


def c_mechpass():
    a = rounds(blk(3, "ci-red"))
    b, c = rounds(blk(3, "proof")), rounds(blk(3, "nosuch"))
    ok = a == ("0", False) and b[0] == c[0] == "1"
    return ok, f"mechanical rc={a[0]} body not read={not a[1]}; judgement rc={b[0]}; unknown rc={c[0]}"


row(f"{P}#4c291696b8", c_mechpass, "a third round after a mechanical, a judgement and an unknown class")


def c_herestring():
    x = Box()
    p = x.sh('set -o pipefail; b=$(printf "hit\\n"; head -c 4000000 /dev/zero | tr "\\0" a); printf "%s" "$b" | grep -q hit; echo $?; grep -q hit <<<"$b"; echo $?')
    return p.stdout.split() == ["141", "0"], f"4 MB body: pipe rc={p.stdout.split()[0]}, here-string rc={p.stdout.split()[-1]}"


row(f"{P}#360bdcfbf1", c_herestring, "grep -q under pipefail on a 4 MB body, piped and as a here-string")


def c_autofix():
    x = Box()
    j = '{"check_runs":[{"name":"closures-autofix","status":"queued"},{"name":"claims-autofix","status":"completed"},{"name":"other","status":"queued"}]}'
    f = x.file("j", j)
    a = x.lib("autofix_inflight h; echo \" $?\"", HPO_BUS_CHECKS=f"cat {f}").stdout.split()
    b = x.lib("autofix_inflight h; echo $?", HPO_BUS_CHECKS="false", HPO_BUS_READ_TRIES="1").stdout.split()
    return a == ["closures-autofix", "0"] and b == ["1"], f"-> {a}; failed read rc={b}"


row(f"{P}#6c476e397c", c_autofix, "autofix_inflight on three check runs and on a failing read")
