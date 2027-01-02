#!/usr/bin/env python3
"""The test box's signed record: its one format, its writer and its reader (R13-GATE-test-box).

    from record import read, publish      read: may this pull request's tests stand on a record, and which
    record.py --self-test

A record says what the test box ran for one head of one pull request. It is a branch of its own,
`testbox/<pr>/<head, 40 hex>/<n>`, numbered from 1, created and never replaced, holding
    RECORD.json   the fields of FIELDS, in `canonical` form
    RECORD.sig    an Ed25519 signature over DOMAIN and those bytes
    logs/...      the whole output of each script, its last line the END mark
NOTHING CALLS `read` YET: R13-GATE-one-door's gate does, after the shadow its design asks for. Once step 4 of that
design is approved, the lead sets up for the owner, under the mandate, the public key at SIGNER on main and the
GitHub rule over `testbox/**`; where the private key lives is open. Until both stand every record is refused.

`publish` answers a number or Refused. It refuses a log that names the machine, a path under /root or /srv, the writer's repository or its key, or a
variable of its environment: `NAME=value`, or a value of VALUE characters or more standing alone. A shorter value
standing alone is not seen. The environment is looked for in each log, its name and the record's strings. The commit's author and committer are AUTHOR, whatever the machine is set to.

`read` answers (record, why). `record` is None, a refusal, or {"n", "red_before", "base", "names": {required name: green}}.
A name the record does not hold is not in `names`. Every doubt, a failed read included, is a refusal.
OWN and NEWEST hold the record's checks, one each; `why` starts with the name of what refused.
Only a pull request whose base is main is read: the key and the programs are main's.

What the signature does not prove: that the scripts ran on `tree`. That rests on the box. What the reader cannot
see: someone who may lift the GitHub rule, deletes a record and sets the rule back.
"""
from __future__ import annotations

import gzip
import hashlib
import importlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from typing import Callable, NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))                      # -I drops the script's directory
import ghapi  # noqa: E402
import prelude  # noqa: E402

REPO = "tvofi/heatpump_optimizer"
SIGNER = "tools/ci/record_signer.pem"              # read from main's tip: a key taken off main counts no more
ED25519 = "MCowBQYDK2VwAyEA"                       # how the base64 of every Ed25519 public key begins (RFC 8410)
DOMAIN = b"hpo-test-record\n"                      # so that a signature made for anything else is none here
END = "HPO-END "                                   # + {"checks":n,"failed":m,"script":...}, a script's last line
AUTHOR = ("hpo-test-box", "hpo-test-box[bot]@users.noreply.github.com")   # no account's address: it credits nobody
VALUE = 12                                         # a shorter environment value alone is any log's ordinary word
NAMES = tuple(f"tests / {n}" for n in prelude.UNITS["tests"])
KEPT = frozenset({"deletion", "update"})           # the GitHub rules without which a number could be taken back
FIELDS = {"schema": int, "n": int, "pr": int, "head": str, "branch": str, "base": str, "tree": str,
          "env": dict, "owed": dict, "rows": list}
ROW = {"script": str, "command": list, "rc": int, "checks": int, "failed": int, "log": str, "sha256": str}
#: Reading the merge as GitHub makes it: no merge driver and no setting of this machine's.
PLAIN = ("-c", "merge.renames=true", "-c", "merge.directoryRenames=conflict", "-c", "merge.renameLimit=7000",
         "-c", f"core.attributesFile={os.devnull}")


class Refused(Exception):
    """A record, or what it is read against, that cannot be used."""


class Owed(NamedTuple):
    """What a head owes against a base: the caller computes it with the base's own programs."""
    commands: "dict[str, dict[str, list[str]]]"     # required name -> script -> argv
    reached: "frozenset[str]"                       # the names today's scoping says the diff reaches
    env: "dict[str, dict[str, str]]"                # required name -> the pins its job runs under


class Entry(NamedTuple):
    raw: bytes
    sig: bytes
    logs: "dict[str, bytes]"


class Now(NamedTuple):
    """The pull request at the moment of reading, and git's answers about it."""
    pr: int
    head: str                                       # its live head
    branch: str                                     # its base branch
    kept: "frozenset[str]"                          # the GitHub rules in force over the record branches
    signed: "Callable[[bytes, bytes], bool]"
    on_branch: "Callable[[str], bool]"              # whether a commit lies on that branch
    holds_fork: "Callable[[str], bool]"             # whether it holds the head's merge base with that branch
    tree: "Callable[[str], str]"                    # of the merge of the head into it, "" on a conflict
    owed: "Callable[[str], Owed]"                   # measured from that commit


def canonical(doc: dict) -> bytes:
    return (json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def parse(raw: bytes) -> dict:
    """The record of `raw`, every field there, none unknown, each of its exact type. A second spelling of one document is refused."""
    try:
        doc = json.loads(raw)
        same = canonical(doc) == raw
    except (ValueError, RecursionError) as e:
        raise Refused(f"format: {e}") from None

    def typed(d, want):
        return type(d) is dict and d.keys() == want.keys() and all(type(d[k]) is t for k, t in want.items())
    if not same or not typed(doc, FIELDS) or not all(typed(r, ROW) for r in doc["rows"]) or doc["schema"] != 1:
        raise Refused("format: not a canonical record of schema 1 with exactly its fields")
    return doc


def scripts(table: dict) -> "dict[str, list[str]]":
    return {name: sorted(under) for name, under in table.items()}


def mark(log: bytes) -> "dict | None":
    """The END mark on a log's last line that is not blank."""
    last = (log.decode("utf-8", "replace").rstrip().splitlines() or [""])[-1]
    try:
        return json.loads(last.removeprefix(END)) if last.startswith(END) else None
    except ValueError:
        return None


def _number(r, n, e, now):
    return [] if r["n"] == n else [f"it is number {r['n']}, on the branch of number {n}"]


def _whose(r, n, e, now):
    return [] if (r["pr"], r["head"]) == (now.pr, now.head) else [f"made for #{r['pr']} at {r['head'][:12]}"]


def _branch(r, n, e, now):
    return [] if r["branch"] == now.branch else [f"tested against {r['branch']}, the base is {now.branch}"]


def _base(r, n, e, now):
    if not re.fullmatch("[0-9a-f]{40}", r["base"]) or not now.on_branch(r["base"]):
        return [f"{r['base'][:12]} is not on {now.branch}"]
    return [] if now.holds_fork(r["base"]) else ["older than the head's merge base"]


def _tree(r, n, e, now):
    return [] if r["tree"] and r["tree"] == now.tree(r["base"]) else ["not the merge of head and base"]


def _owed(r, n, e, now):
    want = now.owed(r["base"])
    bad = [f"{name} is no check a record may hold" for name in r["owed"] if name not in NAMES]
    bad += [f"{name}: not the scripts it owes" for name in r["owed"] if name in NAMES
            and r["owed"][name] != scripts(want.commands).get(name)]
    return bad + [f"{name}: no script, yet the diff reaches it" for name, s in r["owed"].items() if not s and name in want.reached]


def _rows(r, n, e, now):
    want = {s: argv for name in r["owed"] for s, argv in now.owed(r["base"]).commands.get(name, {}).items()}
    got = [(row["script"], row["command"]) for row in r["rows"]]
    return [] if sorted(got) == sorted(want.items()) else ["not one row for each owed script, under its command"]


def _env(r, n, e, now):
    want = now.owed(r["base"]).env
    return [] if r["env"] == {name: want.get(name) for name in r["owed"]} else ["not what the base pins"]


def _logs(r, n, e, now):
    got = {row["log"]: row["sha256"] for row in r["rows"]}
    if len(got) != len(r["rows"]) or got != {path: hashlib.sha256(log).hexdigest() for path, log in e.logs.items()}:
        return ["a log is missing, changed, shared or belongs to no row"]
    return []


def _marks(r, n, e, now):
    return [f"{row['script']}: no end mark that agrees" for row in r["rows"]
            if mark(e.logs.get(row["log"], b"")) != {k: row[k] for k in ("checks", "failed", "script")}]


#: Asked of every number at the head: these say that it is the box's own record, in its own place.
OWN = {"number": _number, "whose": _whose}
#: Asked of the newest, the only one that counts.
NEWEST = {"branch": _branch, "base": _base, "tree": _tree, "owed": _owed, "rows": _rows, "env": _env, "logs": _logs, "marks": _marks}


def green(row: dict) -> bool:
    """A script that checked nothing is not green (ADR-R13-015)."""
    return row["rc"] == 0 and row["failed"] == 0 and row["checks"] > 0


def judge(entries: "dict[int, Entry]", now: Now) -> dict:
    """What the records at one head, one or more, say, or Refused."""
    if not KEPT <= now.kept:
        raise Refused(f"kept: GitHub does not forbid {' and '.join(sorted(KEPT - now.kept))} on the record branches")
    if sorted(entries) != list(range(1, len(entries) + 1)):
        raise Refused(f"gap: the numbers {sorted(entries)} do not run from 1")
    top, docs = len(entries), {}
    for n, e in sorted(entries.items()):
        if not now.signed(e.raw, e.sig):        # before one byte of it is read
            raise Refused(f"signature: number {n} is not signed by the box's key")
        docs[n] = parse(e.raw)
        for rule, ask in {**OWN, **(NEWEST if n == top else {})}.items():
            if bad := ask(docs[n], n, e, now):
                raise Refused(f"{rule}: number {n}: {'; '.join(bad)}")
    ok = {row["script"]: green(row) for row in docs[top]["rows"]}
    return {"n": top, "base": docs[top]["base"], "names": {name: all(ok[s] for s in under) for name, under in docs[top]["owed"].items()},
            "red_before": sum(not all(map(green, docs[n]["rows"])) for n in range(1, top))}


def run(args, data: bytes = b"", env=None) -> "subprocess.CompletedProcess[bytes]":
    return subprocess.run(args, input=data, capture_output=True, env=env)


def git(repo: Path, *args: str, data: bytes = b"", ok=(0,)) -> bytes:
    r = run(["git", "-C", str(repo), *args], data)
    if r.returncode not in ok:
        raise Refused(f"unread: git {' '.join(args[:2])}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.stdout


def yes(repo: Path, *args: str) -> bool:
    """git's yes or no: 0 or 1. Any other end is no answer."""
    r = run(["git", "-C", str(repo), *args])
    if r.returncode not in (0, 1):
        raise Refused(f"unread: git {args[0]}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.returncode == 0


def merged_tree(repo: Path, base: str, head: str) -> str:
    """The tree of `head` merged into `base` as GitHub merges it, "" on a conflict. The box tests this one and the reader computes
    it again. This repository's merge drivers live in a clone's own settings, so with them two machines answer differently:
    the attributes that name them are read from an empty tree."""
    empty = git(repo, "hash-object", "-t", "tree", "-w", "--stdin").decode().strip()
    args = ["git", "-C", str(repo), f"--attr-source={empty}", *PLAIN, "merge-tree", "--write-tree", base, head]
    r = run(args, env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_ATTR_NOSYSTEM": "1"})
    told = r.stdout.decode().split()[:1]            # a clash ends 1 and prints a tree too; a commit that is not there ends 1 and prints none
    if r.returncode not in (0, 1) or not told:
        raise Refused(f"unread: git merge-tree: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return "" if r.returncode else told[0]


def openssl(*args: str, files: "dict[str, bytes]", out: str = "") -> "tuple[bool, bytes]":
    """One openssl call on `files`, which `args` name as {name}; whether it ended well, and the bytes of `out`."""
    with tempfile.TemporaryDirectory() as d:
        for name, data in files.items():
            Path(d, name).write_bytes(data)
        r = run(["openssl", *(a.format(**{n: str(Path(d, n)) for n in (*files, out or "_")}) for a in args)])
        return r.returncode == 0, Path(d, out).read_bytes() if out and r.returncode == 0 else r.stdout


def verifies(pem: bytes, raw: bytes, sig: bytes) -> bool:
    if "".join(pem.decode("ascii", "replace").split("\n")[1:2])[:16] != ED25519:
        raise Refused(f"signer: {SIGNER} on main is no Ed25519 public key")
    return openssl("pkeyutl", "-verify", "-pubin", "-inkey", "{pem}", "-rawin", "-in", "{raw}", "-sigfile", "{sig}",
                   files={"pem": pem, "raw": DOMAIN + raw, "sig": sig})[0]


def sign(key: Path, raw: bytes) -> bytes:
    ok, sig = openssl("pkeyutl", "-sign", "-inkey", str(key), "-rawin", "-in", "{raw}", "-out", "{sig}", files={"raw": DOMAIN + raw}, out="sig")
    if not ok:
        raise Refused("signer: the record could not be signed")
    return sig


def place(pr: int, head: str, n: "int | str") -> str:
    return f"testbox/{pr}/{head}/{n}"


def listed(repo: Path, pr: int, head: str) -> "dict[int, str]":
    """number -> commit of the record branches at a head, as origin lists them now."""
    prefix, out = "refs/heads/" + place(pr, head, ""), {}
    for line in git(repo, "ls-remote", "origin", prefix + "*").decode().splitlines():
        sha, ref = line.split("\t")
        if ref.startswith(prefix):
            if not re.fullmatch("[1-9][0-9]{0,3}", ref.removeprefix(prefix)):
                raise Refused(f"gap: {ref} is no number")
            out[int(ref.removeprefix(prefix))] = sha
    return out


def exact(repo: Path, wanted: str) -> str:
    """The commit of origin's one ref of exactly this name."""
    lines = (line.split("\t") for line in git(repo, "ls-remote", "origin", wanted).decode().splitlines())
    found = [sha for sha, ref in lines if ref == wanted]
    if len(found) != 1:
        raise Refused(f"unread: origin lists {len(found)} refs named {wanted}")
    return found[0]


def entry(repo: Path, sha: str) -> Entry:
    files = {}
    for line in git(repo, "ls-tree", "-r", "-z", sha).decode().split("\0")[:-1]:
        meta, _, path = line.partition("\t")
        if not meta.startswith("100644 blob "):
            raise Refused(f"format: {path} is no plain file")
        files[path] = git(repo, "cat-file", "blob", meta.split()[2])
    if not {"RECORD.json", "RECORD.sig"} <= files.keys():
        raise Refused("format: no RECORD.json with its RECORD.sig")
    return Entry(files.pop("RECORD.json"), files.pop("RECORD.sig"), files)


def read(pr: int, head: str, owed: "Callable[[str, str], Owed]", repo: Path, get=ghapi.get) -> "tuple[dict | None, str]":
    """The module doc's answer for `head` of `pr`. `owed(base, head)` says what that head owes, measured from `base`."""
    def one(path):
        status, _, doc = get(f"repos/{REPO}/{path}")
        if status != 200:
            raise Refused(f"unread: {path}: HTTP {status}")
        return doc
    try:
        p = one(f"pulls/{pr}")
        live, branch = p["head"]["sha"], p["base"]["ref"]
        if live != head:
            raise Refused(f"head: {head[:12]} is no longer the head, {live[:12]} is")
        if branch != "main":
            raise Refused(f"main: the base is {branch}, and the key and the programs are main's")
        refs = listed(repo, pr, head)
        if not refs:
            raise Refused("none: no record at this head")
        tip = exact(repo, f"refs/heads/{branch}")
        git(repo, "fetch", "-q", "--no-tags", "origin", tip, head, *refs.values())
        if run(["git", "-C", str(repo), "cat-file", "-e", f"{tip}:{SIGNER}"]).returncode:
            raise Refused(f"signer: {branch} holds no {SIGNER}")
        pem = git(repo, "show", f"{tip}:{SIGNER}")
        fork = git(repo, "merge-base", head, tip).decode().strip()
        known: "dict[str, Owed]" = {}

        def once(base):
            if base not in known:
                known[base] = owed(base, head)
            return known[base]
        now = Now(pr, head, branch, frozenset(r["type"] for r in one(f"rules/branches/{place(pr, head, 1)}")),
                  lambda raw, sig: verifies(pem, raw, sig),
                  lambda base: run(["git", "-C", str(repo), "cat-file", "-e", f"{base}^{{commit}}"]).returncode == 0
                  and yes(repo, "merge-base", "--is-ancestor", base, tip),
                  lambda base: yes(repo, "merge-base", "--is-ancestor", fork, base),
                  lambda base: merged_tree(repo, base, head), once)
        got = judge({n: entry(repo, sha) for n, sha in refs.items()}, now)
    except Refused as e:
        return None, str(e)
    except Exception as e:  # noqa: BLE001 - whatever goes wrong while a record is read, the record is not believed
        return None, f"unread: {type(e).__name__}: {e}"
    return got, f"record {got['n']}, {got['red_before']} red before it, tested on {branch} at {got['base'][:12]}"


def strings(value) -> "list[str]":
    """Every text a record states, however deep."""
    if type(value) is str:
        return [value]
    inner = value.values() if type(value) is dict else value if type(value) is list else ()
    return [text for item in inner for text in strings(item)]


def unpacked(log: bytes) -> bytes:
    try:
        return gzip.decompress(log) if log[:2] == b"\x1f\x8b" else log
    except (OSError, EOFError, zlib.error):
        raise Refused("privacy: a packed log cannot be unpacked") from None


def environment(logs: "dict[str, bytes]", doc: dict) -> bool:
    """Whether a log, a log's name or the record holds a variable of this process. A value that is the record's own head,
    base, tree or branch is the record's to state."""
    texts = [*(unpacked(b).decode("utf-8", "replace") for b in logs.values()), *logs, *strings(doc)]
    said = {doc["head"], doc["base"], doc["tree"], doc["branch"]}
    held = [(k, v) for k, v in os.environ.items() if v and v not in said]
    return any((len(v) >= VALUE and v in text) or re.search(rf"(?<!\w){re.escape(k)}={re.escape(v)}(?![\w.-])", text)
               for text in texts for k, v in held)


def seat_tool(name: str):
    """An owner of the publishing rule, asked only by the writer: a reader runs without those files."""
    seat_tools = str(HERE.parents[1] / "tools/audit/seat")
    if seat_tools not in sys.path:
        sys.path.append(seat_tools)
    return importlib.import_module(name)


def box(repo: Path, key: Path):
    """ref_privacy's identity of this machine, told what else is the box's own. The writer's two paths are each looked for
    both as given and as resolved: where a link lies on the way, a log may print either."""
    ref_privacy = seat_tool("ref_privacy")
    here = ref_privacy.Identity.of_host()
    own = {str(form()) for path in (repo, key) for form in (path.absolute, path.resolve)}
    return ref_privacy.Identity.made({*here.homes, "/root", "/srv", *own},
                                     {*here.names, socket.gethostname(), socket.gethostname().split(".")[0]},
                                     here.uid, {socket.gethostname()}, here.owner_only)


def leak(repo: Path, commit: str, ref: str, key: Path) -> str:
    """Why pushing this commit would publish the box's name, its paths or a credential, or "", by the two owners of that rule."""
    ref_privacy, content_guard, ident = seat_tool("ref_privacy"), seat_tool("content_guard"), box(repo, key)
    author, committer = git(repo, "log", "-1", "--format=%ae%n%ce", commit).decode().split()
    return ref_privacy.refusal(ref, [("the commit", ref)], ident, [("the author email", author), ("the committer email", committer)]) \
        or "; ".join(content_guard.refusal(str(repo), commit, strict=True, ident=ident))


def publish(doc: dict, logs: "dict[str, bytes]", key: Path, repo: Path) -> int:
    """Sign `doc`, every field but `n`, as the next number at its head, and create its branch. The number, or Refused: a number
    that appeared in the meantime is never written over."""
    n = max(listed(repo, doc["pr"], doc["head"]), default=0) + 1
    raw = canonical({**doc, "n": n})
    parse(raw)
    tree: "dict[str, bytes]" = {"RECORD.json": raw, "RECORD.sig": sign(key, raw), **logs}
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(d, "index"))}
        lines = b"".join(b"100644 %s\t%s\0" % (git(repo, "hash-object", "-w", "--stdin", data=data).strip(), path.encode())
                         for path, data in tree.items())
        run(["git", "-C", str(repo), "update-index", "-z", "--index-info"], lines, env)
        written = run(["git", "-C", str(repo), "write-tree"], env=env).stdout.decode().strip()
    ref = place(doc["pr"], doc["head"], n)
    who = {f"GIT_{role}_{what}": value for role in ("AUTHOR", "COMMITTER") for what, value in zip(("NAME", "EMAIL"), AUTHOR)}
    made = run(["git", "-C", str(repo), "commit-tree", written, "-m", ref], env={**os.environ, **who})
    commit = made.stdout.decode().strip()
    if entry(repo, commit) != Entry(raw, tree["RECORD.sig"], logs):     # git passes over a name it cannot hold, and ends well
        raise Refused("format: a log's name is none git can hold")
    why = "a variable of the environment in what would be published" if environment(logs, doc) else ""
    if why := why or leak(repo, commit, ref, key):
        raise Refused(f"privacy: {why}")
    git(repo, "push", "-q", f"--force-with-lease=refs/heads/{ref}:", "origin", f"{commit}:refs/heads/{ref}")
    return n


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        sys.exit("usage: record.py --self-test")
    import record_selftest
    sys.exit(record_selftest.main())
