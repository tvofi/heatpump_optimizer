"""record.py's self-test: a forged, a missing and a stale record over real branches, a real key and no network.

Every refusal stands beside its control, the same record without the one fault, which must be taken (`CONTROL`), and names
the rule that must refuse it. Each entry of MUTANTS takes one rule out of record.py; the case it names must then go wrong."""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import record as live

sys.path.append(str(live.HERE.parents[1] / "tests"))
sys.path.append(str(live.HERE.parents[1] / "tools/audit/seat"))
import ref_privacy  # noqa: E402
from throwaway_git import throwaway_git_environ, throwaway_git_init  # noqa: E402

FAST, BROWSER, TYPING = "tests / fast (3.14)", "tests / browser", "tests / typing"
COMMANDS = {FAST: {"tests/a.py": ["python3", "tests/a.py"], "tests/b.py": ["python3", "tests/b.py"]}, BROWSER: {},
            TYPING: {"tests/typing_ruler.py": ["python3", "tests/typing_ruler.py", "--mypy"]}}
ENV = {name: {"python": "3.14", "node": "22", "requirements": "0" * 64} for name in COMMANDS}
ALL = frozenset({"deletion", "update", "creation"})


def output(script, checks=3, failed=0):
    return b"  ok   something\n" + live.END.encode() + json.dumps({"script": script, "checks": checks, "failed": failed}).encode() + b"\n"


class World:
    """An origin with a main that moved on, a branch beside it, a pull request's head, and the box's key on main."""

    def __init__(self, d: Path):
        self.origin, self.repo, self.reader = d / "origin", d / "box", d / "reader"
        self.key, self.other = d / "key.pem", d / "other.pem"
        for path in (self.origin, self.repo, self.reader):
            path.mkdir()
        throwaway_git_init(self.origin, "-q", "--bare", "-b", "main")
        throwaway_git_init(self.repo, "-q", "-b", "main")
        throwaway_git_init(self.reader, "-q", "-b", "main")     # holds nothing but what it fetches
        for repo in (self.repo, self.reader):
            self.git("remote", "add", "origin", str(self.origin), repo=repo)
        for key in (self.key, self.other):
            subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(key)], check=True, capture_output=True)
        pem = subprocess.run(["openssl", "pkey", "-in", str(self.key), "-pubout"], check=True, capture_output=True).stdout
        rsa = subprocess.run("openssl genrsa 2048 | openssl rsa -pubout", shell=True, check=True, capture_output=True).stdout
        self.old = self.commit("old", {"f": "1\n"}, [])
        self.fork = self.commit("fork", {"f": "1\n", live.SIGNER: pem, "list": "a\n", ".gitattributes": "list merge=joined\n"}, [self.old])
        self.head = self.commit("head", {"f": "2\n", live.SIGNER: pem, "list": "a\n", ".gitattributes": "list merge=joined\n"}, [self.fork])
        self.forged_key = self.commit("the head brings a key of its own", {"f": "2\n", live.SIGNER: self.public(self.other), "list": "a\n",
                                                                                   ".gitattributes": "list merge=joined\n"}, [self.fork])
        self.clash = self.commit("clash", {"f": "1\n", live.SIGNER: pem, "list": "b\n", ".gitattributes": "list merge=joined\n"}, [self.fork])
        self.base = self.commit("main moved", {"f": "1\n", live.SIGNER: pem, "list": "c\n", ".gitattributes": "list merge=joined\n"}, [self.fork])
        self.tip = self.commit("main moved again", {"f": "1\n", "g": "1\n", live.SIGNER: pem, "list": "c\n",
                                                   ".gitattributes": "list merge=joined\n"}, [self.base])
        self.beside = self.commit("another branch", {"f": "1\n", live.SIGNER: pem, "h": "1\n"}, [self.fork])
        self.keyless = self.commit("no key", {"f": "1\n"}, [self.base])
        self.rsa = self.commit("another kind of key", {"f": "1\n", live.SIGNER: rsa}, [self.base])
        for repo in (self.repo, self.reader):
            self.git("config", "merge.joined.driver", "true", repo=repo)        # a clone's own driver ends every clash well
            (repo / ".gitattributes").write_text("list merge=joined\n")         # as in a checkout: merge-tree reads the work tree's
        for name, sha in (("main", self.tip), ("beside", self.beside), ("keyless", self.keyless), ("rsa", self.rsa),
                          ("pr", self.head), ("pr2", self.clash), ("pr3", self.forged_key)):
            self.git("push", "-q", "origin", f"{sha}:refs/heads/{name}")

    def git(self, *args, data=b"", repo=None):
        return subprocess.run(["git", "-C", str(repo or self.repo), *args], input=data, check=True, capture_output=True).stdout.decode().strip()

    def public(self, key):
        return subprocess.run(["openssl", "pkey", "-in", str(key), "-pubout"], check=True, capture_output=True).stdout

    def commit(self, subject, files, parents, links=()):
        root: dict = {}
        for path, text in files.items():
            *dirs, name = path.split("/")
            at = root
            for part in dirs:
                at = at.setdefault(part, {})
            at[name] = text if isinstance(text, bytes) else text.encode()

        def tree(node):
            return self.git("mktree", data="".join(
                f"040000 tree {tree(v)}\t{k}\n" if isinstance(v, dict) else f"{'120000' if k in links else '100644'} blob {self.git('hash-object', '-w', '--stdin', data=v)}\t{k}\n"
                for k, v in node.items()).encode())
        return self.git("commit-tree", tree(root), "-m", subject, *(x for p in parents for x in ("-p", p)))

    def clear(self):
        for ref in self.git("ls-remote", "origin", "refs/heads/record/*", "refs/heads/testbox/*", "refs/heads/a/*").splitlines():
            subprocess.run(["git", "-C", str(self.origin), "update-ref", "-d", ref.split("\t")[1]], check=True)
        self.main_at(self.tip)

    def main_at(self, sha):
        """Origin's main at `sha`, or no main at all."""
        args = ["refs/heads/main", sha] if sha else ["-d", "refs/heads/main"]
        subprocess.run(["git", "-C", str(self.origin), "update-ref", *args], check=True)

    def doc(self, red=(), names=tuple(COMMANDS), **over):
        """(the fields of a good record but `n`, its logs); the scripts of `red` failed one check."""
        owed = {name: sorted(COMMANDS[name]) for name in names}
        rows, logs = [], {}
        for name in names:
            for script, argv in COMMANDS[name].items():
                path, failed = f"logs/{Path(script).name}.txt", int(script in red)
                logs[path] = output(script, failed=failed)
                rows.append({"script": script, "command": argv, "rc": failed, "checks": 3, "failed": failed, "log": path,
                             "sha256": hashlib.sha256(logs[path]).hexdigest()})
        return {"schema": 1, "pr": 7, "head": self.head, "branch": "main", "base": self.base,
                "tree": live.merged_tree(self.repo, self.base, self.head), "env": {name: ENV[name] for name in names},
                "owed": owed, "rows": rows, **over}, logs

    def force(self, n, doc, logs, key=None, sig=None, where=None, raw=None, extra=None, domain=None, links=()):
        """Put a record on origin as a forger with push rights would: no number, form or rule is asked."""
        raw = raw or live.canonical({"n": n, **doc} if "n" not in doc else doc)
        if sig is None:
            data = (live.DOMAIN if domain is None else domain) + raw
            sig = live.openssl("pkeyutl", "-sign", "-inkey", str(key or self.key), "-rawin", "-in", "{raw}", "-out", "{sig}",
                               files={"raw": data}, out="sig")[1]
        files = {"RECORD.json": raw, "RECORD.sig": sig, **logs, **(extra or {})}
        commit = self.commit("record", {k: v for k, v in files.items() if v is not None}, [], links)
        self.git("push", "-q", "-f", "origin", f"{commit}:refs/heads/{where or live.place(7, self.head, n)}")
        return raw, sig


def relog(doc, logs, path, text):
    """One log replaced, its hash in the record made to fit."""
    return ({**doc, "rows": [{**r, "sha256": hashlib.sha256(text).hexdigest()} if r["log"] == path else r for r in doc["rows"]]},
            {**logs, path: text})


def row(doc, **over):
    return {**doc, "rows": [{**doc["rows"][0], **over}, *doc["rows"][1:]]}


CONTROL = "taken"           # a record that must be believed
A, LOG = "tests/a.py", "logs/a.py.txt"


def cases(m, w: World):
    """label -> (what to put on origin, what differs in the reading, the rule that must refuse it or CONTROL)."""
    good, logs = w.doc()
    red, redlogs = w.doc(red=(A,))

    def put(n, doc, its, **k): return lambda: w.force(n, doc, its, **k)
    def seq(*steps): return lambda: [s() for s in steps]

    def copied(n):
        """The bytes and the signature of a green number 1, pushed again as number n."""
        def go():
            raw, sig = w.force(1, good, logs)
            w.force(2, red, redlogs)
            w.force(n, good, logs, raw=raw, sig=sig)
        return go
    short = {**good, "rows": good["rows"][1:]}
    fine = live.canonical({"n": 1, **good})

    def also(sha, name): return lambda: w.git("push", "-q", "origin", f"{sha}:refs/heads/a/refs/heads/{name}")
    def main_at(sha): return lambda: w.main_at(sha)
    out = {
        "a whole record": (put(1, good, logs), {}, CONTROL),
        "main moved on after it": (put(1, {**good, "base": w.fork, "tree": live.merged_tree(w.repo, w.fork, w.head)}, logs), {}, CONTROL),
        "red, then green as the next number": (seq(put(1, red, redlogs), put(2, good, logs)), {}, CONTROL),
        "a branch whose name ends in the base's": (seq(also(w.keyless, "main"), put(1, good, logs)), {}, CONTROL),
        # forged
        "signed with another key": (put(1, good, logs, key=w.other), {}, "signature"),
        "signed with a key only the head brings": (put(1, {**good, "head": w.forged_key, "tree": live.merged_tree(w.repo, w.base, w.forged_key)},
                                                      logs, key=w.other, where=live.place(7, w.forged_key, 1)), {"head": w.forged_key}, "signature"),
        "no signature": (put(1, good, logs, sig=b""), {}, "signature"),
        "one byte changed after the signing": (put(1, good, logs, raw=fine.replace(b'"rc":0', b'"rc":1', 1), sig=m.sign(w.key, fine)), {}, "signature"),
        "a signature the key made for something else": (put(1, good, logs, domain=b""), {}, "signature"),
        "an older number with another key": (seq(put(1, red, redlogs, key=w.other), put(2, good, logs)), {}, "signature"),
        "a green record copied over a red one's place as the next number": (copied(3), {}, "number"),
        "a record of another pull request": (put(1, {**good, "pr": 8}, logs), {}, "whose"),
        "a record of another head": (put(1, {**good, "head": w.fork}, logs), {}, "whose"),
        "a log changed": (put(1, good, {**logs, LOG: output(A, checks=4)}), {}, "logs"),
        "a file that belongs to no row": (put(1, good, logs, extra={"logs/more.txt": b"x"}), {}, "logs"),
        "a log that is a link": (put(1, good, logs, links=("a.py.txt",)), {}, "format"),
        "one log for two rows": (put(1, row(good, log=good["rows"][1]["log"], sha256=good["rows"][1]["sha256"]), {k: v for k, v in logs.items() if k != LOG}), {}, "logs"),
        "signed bytes that are no JSON": (put(1, good, logs, raw=b"{nothing"), {}, "format"),
        "two spellings of one field": (put(1, good, logs, raw=b'{"branch":"x",' + fine[1:]), {}, "format"),
        "a field nobody knows": (put(1, {**good, "verdict": "green"}, logs), {}, "format"),
        "a row's field nobody knows": (put(1, row(good, waived=True), logs), {}, "format"),
        "true where a number belongs": (put(1, row(good, rc=False), logs), {}, "format"),
        "a script that never finished, its return code null": (put(1, row(good, rc=None), logs), {}, "format"),
        "another schema": (put(1, {**good, "schema": 2}, logs), {}, "format"),
        "a tree that is not the merge": (put(1, {**good, "tree": w.git("rev-parse", w.head + "^{tree}")}, logs), {}, "tree"),
        "a check no record may hold": (put(1, {**good, "owed": {**good["owed"], "codeql / Analyze (python)": []}}, logs), {}, "owed"),
        "another command for a script": (put(1, row(good, command=["python3", A, "--sample"]), logs), {}, "rows"),
        # missing
        "no record": (seq(), {}, "none"),
        "a true record under the old name": (put(1, good, logs, where=f"record/7/{w.head}/1"), {}, "none"),
        "no main on origin, only a branch whose name ends in its path": (
            seq(main_at(""), also(w.tip, "main"), put(1, good, logs)), {}, "unread"),
        "number 1 taken away": (put(2, good, logs), {}, "gap"),
        "a place that is no number": (seq(put(1, good, logs), put(1, good, logs, where=live.place(7, w.head, "01"))), {}, "gap"),
        "a red number 1 deleted, a green one in its place, and no rule against it": (
            seq(put(1, red, redlogs), w.clear, put(1, good, logs)), {"kept": frozenset()}, "kept"),
        "a red number 2 deleted, green number 1 left, and no rule against it": (
            seq(put(1, good, logs), put(2, red, redlogs), lambda: w.git("push", "-q", "origin", f":refs/heads/{live.place(7, w.head, 2)}")),
            {"kept": frozenset({"non_fast_forward"})}, "kept"),
        "GitHub forbids nothing on the branches": (put(1, good, logs), {"kept": frozenset()}, "kept"),
        "GitHub forbids only to delete": (put(1, good, logs), {"kept": frozenset({"deletion"})}, "kept"),
        "no signature file": (put(1, good, logs, extra={"RECORD.sig": None}), {}, "format"),
        "a field left out": (put(1, {k: v for k, v in good.items() if k != "env"}, logs), {}, "format"),
        "a row left out": (put(1, short, {k: v for k, v in logs.items() if k != LOG}), {}, "rows"),
        "a row twice": (put(1, {**good, "rows": [good["rows"][0], *good["rows"]]}, logs), {}, "rows"),
        "a script left out of what it owes": (put(1, {**short, "owed": {**good["owed"], FAST: ["tests/b.py"]}},
                                                  {k: v for k, v in logs.items() if k != LOG}), {}, "owed"),
        "a log left out": (put(1, good, {k: v for k, v in logs.items() if k != LOG}), {}, "logs"),
        "a log without its end mark": (put(1, *relog(good, logs, LOG, b"  ok   something\n")), {}, "marks"),
        "text after the end mark": (put(1, *relog(good, logs, LOG, output(A) + b"Killed\n")), {}, "marks"),
        "an end mark of another script": (put(1, *relog(good, logs, LOG, output("tests/b.py"))), {}, "marks"),
        "an end mark with a failure the row leaves out": (put(1, *relog(good, logs, LOG, output(A, failed=1))), {}, "marks"),
        "no script, and today's scoping reaches the check": (put(1, good, logs), {"reached": frozenset({BROWSER})}, "owed"),
        "no key on main": (seq(main_at(w.keyless), put(1, good, logs)), {}, "signer"),
        "a key of another kind": (seq(main_at(w.rsa), put(1, good, logs)), {}, "signer"),
        # stale
        "the head moved on": (put(1, good, logs), {"live": w.clash}, "head"),
        "a record tested against another base": (put(1, {**good, "branch": "beside"}, logs), {}, "branch"),
        "a true record on a pull request whose base is not main": (
            put(1, {**good, "branch": "beside", "base": w.fork, "tree": live.merged_tree(w.repo, w.fork, w.head)}, logs),
            {"branch": "beside"}, "main"),
        "a base that is not on its branch": (put(1, {**good, "base": w.beside, "tree": live.merged_tree(w.repo, w.beside, w.head)}, logs), {}, "base"),
        "a base nobody has": (put(1, {**good, "base": "1" * 40}, logs), {}, "base"),
        "a base older than the head's own": (put(1, {**good, "base": w.old, "tree": live.merged_tree(w.repo, w.old, w.head)}, logs), {}, "base"),
        "a script owed since": (put(1, good, logs), {"commands": {**COMMANDS, BROWSER: {"tests/card_browser.mjs": ["node", "x"]}}}, "owed"),
        "the pins moved": (put(1, good, logs), {"env": {**ENV, FAST: {**ENV[FAST], "python": "3.13"}}}, "env"),
        "a head that clashes with its base": (put(1, {**good, "head": w.clash, "tree": ""}, logs, where=live.place(7, w.clash, 1)),
                                              {"head": w.clash}, "tree"),
        "a head that clashes with its base, and this clone's driver hides it": (
            put(1, {**good, "head": w.clash, "tree": w.git("merge-tree", "--write-tree", w.base, w.clash)}, logs, where=live.place(7, w.clash, 1)),
            {"head": w.clash}, "tree"),
        # a failed read
        "GitHub does not answer": (put(1, good, logs), {"status": 502}, "unread"),
        "GitHub answers something else": (put(1, good, logs), {"shape": []}, "unread"),
        "what it owes cannot be told": (put(1, good, logs), {"commands": None}, "unread"),
    }
    return out


def ask(m, w, facts):
    """`read` with GitHub's answers made up; git's are real."""
    head = facts.get("head", w.head)

    def get(path, params=None):
        doc = {"head": {"sha": facts.get("live", head)}, "base": {"ref": facts.get("branch", "main")}} if "/pulls/" in path \
            else [{"type": t} for t in facts.get("kept", ALL)]
        return facts.get("status", 200), {}, facts.get("shape", doc)

    def owed(base, head):
        if facts.get("commands", 1) is None:
            raise OSError("closures.json")
        return m.Owed(facts.get("commands", COMMANDS), facts.get("reached", frozenset()), facts.get("env", ENV))
    return m.read(7, head, owed, w.reader, get)


def outcome(m, w, step) -> "tuple[str, str]":
    act, facts, _ = step
    w.clear()
    act()
    got, why = ask(m, w, facts)
    return (CONTROL if got else why.split(":")[0]), why


#: (the rule taken out, the text that holds it, what stands there instead, the case that must go wrong)
MUTANTS = [
    ("the signature", "if not now.signed(e.raw, e.sig):", "if False:", "signed with another key"),
    ("every number is signed", "if not now.signed(e.raw, e.sig):", "if n == top and not now.signed(e.raw, e.sig):", "an older number with another key"),
    ("the domain", 'DOMAIN = b"hpo-test-record\\n"', 'DOMAIN = b""', "a signature the key made for something else"),
    ("the key is the base branch's", '"show", f"{tip}:{SIGNER}"', '"show", f"{head}:{SIGNER}"', "signed with a key only the head brings"),
    ("one kind of key", "[:16] != ED25519", "[:0]", "a key of another kind"),
    ("the exact ref name", "if ref == wanted", "if True", "a branch whose name ends in the base's"),
    ("the live head", "if live != head:", "if False:", "the head moved on"),
    ("main only", 'if branch != "main":', "if False:", "a true record on a pull request whose base is not main"),
    ("the GitHub rule", "if not KEPT <= now.kept:", "if False:", "GitHub forbids only to delete"),
    ("the gap", "if sorted(entries) != list(range(1, len(entries) + 1)):", "if False:", "number 1 taken away"),
    ("GitHub's merge", 'f"--attr-source={empty}", ', '', "a head that clashes with its base, and this clone's driver hides it"),
    ("one spelling", "same = canonical(doc) == raw", "same = True", "two spellings of one field"),
    ("exact types", "type(d[k]) is t", "isinstance(d[k], t)", "true where a number belongs"),
    ("the lowest base", "if now.holds_fork(r[\"base\"])", "if True", "a base older than the head's own"),
    ("today's scoping", "if not s and name in want.reached", "if False", "no script, and today's scoping reaches the check"),
    *((f"the rule {name}", f'"{name}": _{name}', f'"{name}": lambda *a: []', label) for name, label in (
        ("number", "a green record copied over a red one's place as the next number"), ("whose", "a record of another pull request"),
        ("branch", "a record tested against another base"), ("base", "a base that is not on its branch"),
        ("tree", "a tree that is not the merge"), ("owed", "a script left out of what it owes"), ("rows", "a row left out"),
        ("env", "the pins moved"), ("logs", "a log changed"), ("marks", "a log without its end mark"))),
]


def variant(src, old, new):
    m = types.ModuleType("record_variant")
    m.__file__ = live.__file__
    exec(compile(src.replace(old, new), "record_variant", "exec"), m.__dict__)  # noqa: S102 - the program with one rule out
    return m


STRANGE = (None, True, False, 0, 1, -1, 2, 1.0, "", "x", "0" * 40, [], ["x"], {}, {"x": "x"})


def corpus(w):
    """(what was changed, whether it was still believed green) for a good record with every field, at both levels, left out,
    or put to each of STRANGE, and signed: pure decision, no git."""
    good, logs = w.doc()
    good = {"n": 1, **good}
    now = live.Now(7, w.head, "main", ALL, lambda raw, sig: True, lambda b: b == w.base, lambda b: b == w.base,
                   lambda b: good["tree"], lambda b: live.Owed(COMMANDS, frozenset(), ENV))

    def believed(doc):
        try:
            return all(live.judge({1: live.Entry(live.canonical(doc), b"", logs)}, now)["names"].get(n) is True for n in COMMANDS)
        except Exception:  # noqa: BLE001 - `read` turns any of them into a refusal
            return False
    yield "nothing", believed(good)
    for top, table in ((True, good), (False, good["rows"][0])):
        for field, value in table.items():
            changed = [("left out", {k: v for k, v in table.items() if k != field})]
            changed += [(repr(x), {**table, field: x}) for x in STRANGE if (type(x), x) != (type(value), value)]
            for how, other in changed:
                yield f"{'' if top else 'row '}{field} {how}", believed(other if top else {**good, "rows": [other, *good["rows"][1:]]})


def answers(w):
    """(label, got, want) beyond taken or refused."""
    w.clear()
    red, logs = w.doc(red=(A,))
    w.force(1, red, logs)
    got = ask(live, w, {})[0]
    yield "a red script makes its own check red, and no other", got and got["names"], {FAST: False, BROWSER: True, TYPING: True}
    good, goodlogs = w.doc()
    yield "`publish` takes the next number", live.publish(good, goodlogs, w.key, w.repo), 2
    got, why = ask(live, w, {})
    yield "green after red is green, and the red is told", got and (got["n"], got["red_before"], got["names"]), (2, 1, dict.fromkeys(COMMANDS, True))
    yield "the text tells it too", why, f"record 2, 1 red before it, tested on main at {w.base[:12]}"
    yield "`publish` counts on", live.publish(red, logs, w.key, w.repo), 3
    yield "red after green is red", ask(live, w, {})[0]["names"][FAST], False
    was, live.listed = live.listed, lambda *a: {1: "", 2: ""}
    try:
        live.publish(good, goodlogs, w.key, w.repo)
        late = "written over"
    except live.Refused as e:
        late = str(e).split(":")[0]
    finally:
        live.listed = was
    yield "a number that appeared meanwhile is not written over", (late, ask(live, w, {})[0]["names"][FAST]), ("unread", False)
    w.clear()
    part, partlogs = w.doc(names=(TYPING,))
    w.force(1, part, partlogs)
    yield "a check the record does not hold is not named", ask(live, w, {})[0]["names"], {TYPING: True}
    for label, over in (("a script that checked nothing", {"checks": 0}), ("a return code beside a clean mark", {"rc": 137})):
        w.clear()
        doc, its = w.doc()
        doc, its = relog(row(doc, **over), its, LOG, output(A, checks=over.get("checks", 3)))
        w.force(1, doc, its)
        yield f"{label} is not green", ask(live, w, {})[0]["names"][FAST], False
    for label, call, rule in (
            ("git's failure is no answer to a question", lambda: live.yes(w.repo, "merge-base", "--is-ancestor", "1" * 40, w.tip), "unread"),
            ("a merge git cannot make is no clash", lambda: live.merged_tree(w.repo, "1" * 40, w.head), "unread"),
            ("a log git cannot name is not left out in silence", lambda: live.publish(w.doc()[0], {"../x": b""}, w.key, w.repo), "format"),
            ("a key that is not there signs nothing", lambda: live.sign(w.key.with_name("gone"), b"x"), "signer")):
        try:
            said = repr(call())
        except live.Refused as e:
            said = str(e).split(":")[0]
        yield label, said, rule
    yield "the signed bytes have one spelling", live.canonical({"b": [1, "\u00e5"], "a": {"d": 0, "c": ""}}), '{"a":{"c":"","d":0},"b":[1,"\u00e5"]}\n'.encode()
    tried = dict(corpus(w))
    yield f"of {len(tried)} strange records only the whole one is believed", [k for k, v in tried.items() if v], ["nothing"]
    w.clear()
    none, nologs = w.doc(names=(BROWSER,))
    yield "`publish` begins at 1", live.publish(none, nologs, w.key, w.repo), 1
    yield "a record of a check that owes no script is taken", ask(live, w, {})[0]["names"], {BROWSER: True}
    r = subprocess.run([sys.executable, "-I", live.__file__], capture_output=True, text=True)
    yield "the program alone only says how it is called", (r.returncode, r.stderr[:16]), (1, "usage: record.py")
    tools = w.key.parent / "tools"
    tools.mkdir()
    (tools / "openssl").write_text("#!/bin/sh\nexit 1\n")
    (tools / "openssl").chmod(0o755)
    r = subprocess.run([sys.executable, live.__file__, "--self-test"], capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"})
    yield "with an openssl that makes no key the self-test says so, in one line", \
        (r.returncode, "Traceback" in r.stderr, "Ed25519" in r.stdout, len(r.stdout.splitlines())), (1, False, True, 1)
    with_driver = w.git("merge-tree", "--write-tree", w.base, w.clash)
    yield "the clone's own merge driver ends the clash, so the test below can fail", bool(with_driver), True
    yield "the merge is GitHub's, not this clone's", live.merged_tree(w.repo, w.base, w.clash), ""
    try:
        live.publish({**good, "verdict": "green"}, goodlogs, w.key, w.repo)
        said = "published"
    except live.Refused as e:
        said = str(e).split(":")[0]
    yield "`publish` writes no record its reader would not take", said, "format"
    # Paths under the temp root are refused by another rule on some machines, so these lie outside it; nothing is made there.
    outside, link = Path("/opt/box-of-the-test"), w.key.parent / "link"
    link.symlink_to(outside)
    for what, paths in (("repository", (link / "tree", w.key)), ("key", (w.repo, link / "signing.pem"))):
        given = link / ("tree" if what == "repository" else "signing.pem")
        homes = live.box(*paths).homes
        yield f"a {what} behind a link is looked for as given and as resolved", \
            [str(given) in homes, str(outside / given.name) in homes], [True, True]
    yield "a log naming a repository outside the temp root is a leak", \
        ref_privacy.leaks(f"in {outside}/tree/x", live.box(outside / "tree", w.key)), ["home-directory"]
    naming = w.commit("a log", {"logs/a.txt": f"read {outside}/signing.pem\n"}, [])
    yield "a commit naming a key outside the temp root is a leak", \
        bool(live.leak(w.repo, naming, live.place(7, w.head, 9), outside / "signing.pem")), True
    were, named = dict(os.environ), socket.gethostname
    socket.gethostname = lambda: "box-of-the-test.invalid"
    other = dict.fromkeys(("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"), "someone")
    other.update(dict.fromkeys(("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"), "someone@box-of-the-test"))
    os.environ.update({"HPO_SELFTEST_SHORT": "abc", "HPO_SELFTEST_LONG": "only-the-box-knows-this",
                       "HPO_SELFTEST_TWELVE": "twelve-chars", "HPO_SELFTEST_SAID": w.head})

    def sent(doc, its):
        try:
            return live.publish(doc, its, w.key, w.repo)
        except live.Refused as e:
            return str(e).split(":")[0]
        except Exception as e:  # noqa: BLE001 - `publish` promises a number or Refused; the case tells what came instead
            return type(e).__name__

    def published(text):
        return sent(*relog(good, goodlogs, LOG, text + b"\n" + output(A)))
    try:
        for label, text in (("names the box's temp root", b"/t" + b"mp/claude" + b"-7/x"), ("holds a token", b"gh" + b"p_" + b"A1" * 18),
                            ("holds an address", b"somebody@" + b"mail.se"), ("names the machine", b"ran on box-of-the-test"),
                            ("names a path under /root", b"/root/x/y"), ("names a path under /srv", b"in /srv/x/y"),
                            ("holds a variable of the environment", b"HPO_SELFTEST_SHORT=abc"),
                            ("holds an environment value", b"got only-the-box-knows-this"),
                            ("names the writer's repository", str(w.repo).encode()), ("names the key", str(w.key).encode()),
                            ("holds an environment value of twelve characters", b"got twelve-chars")):
            yield f"`publish` keeps a log that {label} off origin", published(text), "privacy"
        packed = gzip.compress(b"got only-the-box-knows-this\n", mtime=0)
        yield "`publish` reads a packed log", sent(*relog(good, goodlogs, LOG, packed)), "privacy"
        yield "a cut packed log is refused", sent(*relog(good, goodlogs, LOG, packed[:-5])), "privacy"
        renamed = "logs/only-the-box-knows-this.txt"
        yield "`publish` keeps an environment value in a log's name off origin", sent(
            row(good, log=renamed), {renamed if path == LOG else path: text for path, text in goodlogs.items()}), "privacy"
        yield "`publish` keeps it out of the name of a log no row names", sent(good, {**goodlogs, renamed: b"x"}), "privacy"
        yield "`publish` keeps an environment value in a command off origin", sent(
            row(good, command=[*good["rows"][0]["command"], "only-the-box-knows-this"]), goodlogs), "privacy"
        n = published(b"roles/root-cause.md HPO_SELFTEST_SHORT=abcd at " + w.head.encode())
        yield "`publish` takes words that only look like those", n, 2
        yield "`publish` takes a longer variable whose name ends in a shorter one", published(b"MY_HPO_SELFTEST_SHORT=abc"), 3
        os.environ.update(other)                    # what this machine calls its user is not what the commit says
        n = published(b"once more")
        sha = w.git("ls-remote", "origin", "refs/heads/" + live.place(7, w.head, n)).split("\t")[0]
        yield "the commit's author and committer are the fixed ones", sha and w.git("log", "-1", "--format=%an|%ae|%cn|%ce", sha), \
            "|".join(("hpo-test-box", "hpo-test-box[bot]@users.noreply.github.com") * 2)
    finally:
        socket.gethostname = named
        os.environ.clear()
        os.environ.update(were)
    yield "the names are the eight of the `tests` unit that a pull request owes", len(live.NAMES), 8
    import gate
    yield "and all of them are required", [n for n in live.NAMES if n not in gate.REQUIRED["pr"]], []


def main() -> int:
    if not live.openssl("genpkey", "-algorithm", "ed25519", files={})[0]:
        print("record self-test: not run: this openssl cannot make an Ed25519 key; put OpenSSL 3 first on PATH")
        return 1
    with throwaway_git_environ(), tempfile.TemporaryDirectory() as d:
        os.environ.update({f"GIT_{who}_EMAIL": "70032254+tvofi@users.noreply.github.com" for who in ("AUTHOR", "COMMITTER")})
        w = World(Path(d))
        table, bad, count = cases(live, w), [], 0
        for label, step in table.items():
            got, why = outcome(live, w, step)
            count += 1
            bad += [] if got == step[2] else [f"{label}: got {got!r} ({why}), want {step[2]!r}"]
        src = Path(live.__file__).read_text()
        for rule, old, new, label in MUTANTS:
            count += 2
            bad += [] if src.count(old) == 1 else [f"{rule}: its text stands {src.count(old)} times in record.py"]
            got, why = outcome(variant(src, old, new), w, table[label])
            bad += [] if got != table[label][2] else [f"without {rule} `{label}` still answers {got!r}"]
        for label, got, want in answers(w):
            count += 1
            bad += [] if got == want else [f"{label}: got {got!r}, want {want!r}"]
    print(*(f"FAIL {b}" for b in bad), sep="\n", end="\n" if bad else "")
    print(f"record self-test: {count} checks, {len(bad)} failed")
    return int(bool(bad))
