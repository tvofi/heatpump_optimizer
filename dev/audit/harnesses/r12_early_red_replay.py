#!/usr/bin/env python3
"""#3656: what an early return on an owed red would have done over past reviewer dispatches.

    python3 -I dev/audit/harnesses/r12_early_red_replay.py [--last N] [--refs PREFIX] [--repo OWNER/NAME] [--save FILE]
    python3 -I dev/audit/harnesses/r12_early_red_replay.py --from FILE
    python3 -I dev/audit/harnesses/r12_early_red_replay.py --self-test

The rule is `merge_train.first_owed_red`, the function a live watcher in the reviewer's seat would
call, replayed over the run stamps GitHub recorded at the reviewed head (`filter=all`); a cancelled
owed run is red there. The owed set is what gate.py can owe (`gating_names` of the recorded
ruleset) less `gate` itself, whose edit-run failure is a deferral, and the raise gate, whose red
waits for the owner: the two reds red_timing.py leaves out as well.

A dispatch is the first commit of its nonce that adds PAYLOAD.json under PREFIX (default
refs/remotes/origin/dispatch/reviewer-rev-, which `git fetch origin` fills); its PROMPT.md names the
pull request, the head and the bus nonce, and the verdict is the first review or comment there that
carries the nonce. The newest N (default 20) that read whole are replayed. One that does not is
UNREAD, named with its reason, replaced by the next older one, and counted nowhere.

The watcher RETURNS where the rule is red no later than the verdict. A return is WRONG when the
reviewer said `merge`, or when no owed check's last run at that head is red any more: the red cleared
without a push. Every disagreement is listed, a wrong return as WRONG. `minutes_saved` sums verdict less return (or less the
dispatch, where the red was already there) over the returns that are not wrong.

Reads GitHub through GETs only, about five a dispatch; --save records the input, --from replays it offline.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import importlib.util
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hpo_d14_gh_inputs", Path(__file__).with_name("r12_d14_gh_inputs.py"))
gh_inputs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gh_inputs)
ROOT = gh_inputs.repo_root(__file__)
sys.path.insert(0, str(ROOT / "tools/audit/seat"))
import merge_train as mt  # noqa: E402
import review_strength  # noqa: E402

PROMPT = re.compile(r"PR #(\d+) of \S+, at head ([0-9a-f]{40})\. Bus nonce: ([0-9a-f]{32})\.")
RUN_KEYS = ("name", "status", "conclusion", "started_at", "completed_at")


def owed_names() -> "list[str]":
    contexts = json.loads(mt.REQUIRED_CONTEXTS.read_text())["contexts"]
    return [n for n in mt.judged(mt.gating_names(contexts)) if n not in (mt.GATE, mt.RAISE_GATE)]


def dispatches(git, prefix: str) -> "list[dict]":
    """Every reviewer dispatch under <prefix>, newest first; one nonce fired twice is one dispatch, at its first firing."""
    rc, out, err = git.call("for-each-ref", "--format=%(refname)", f"{prefix}*")
    if rc:
        raise SystemExit(f"r12_early_red_replay: the dispatch refs could not be listed: {err.strip()[:200]}")
    got = []
    for ref in out.split():
        for line in git.call("log", "--diff-filter=A", "--format=%H %ct", ref, "--", "PAYLOAD.json")[1].splitlines():
            sha, ct = line.split()
            m = PROMPT.search(git.call("show", f"{sha}:PROMPT.md")[1])
            got.append({"ref": ref.rsplit("/", 1)[1], "commit": sha, "at": gh_inputs.fmt_iso(datetime.fromtimestamp(
                int(ct), gh_inputs.timezone.utc)), **(dict(pr=int(m[1]), head=m[2], nonce=m[3]) if m else {})})
    first = {d.get("nonce", d["commit"]): d for d in sorted(got, key=lambda d: d["at"], reverse=True)}
    return sorted(first.values(), key=lambda d: d["at"], reverse=True)


def read(gh, repo: str, d: dict) -> "str | None":
    """Fill <d> with its head's runs and its verdict; the reason when either is unread."""
    if "head" not in d:
        return "its prompt names no pull request, head and nonce"
    runs, err = gh.get_list(f"repos/{repo}/commits/{d['head']}/check-runs?filter=all", key="check_runs")
    if err or not runs:
        return f"check runs at {d['head'][:12]}: {err or 'none recorded'}"
    said = []
    for path, stamp in ((f"pulls/{d['pr']}/reviews", "submitted_at"), (f"issues/{d['pr']}/comments", "created_at")):
        items, err = gh.get_list(f"repos/{repo}/{path}")
        if err:
            return f"{path}: {err}"
        for i in items:
            v, _ = gh_inputs.parse_verdict(i.get("body"))
            n = review_strength.NONCE_RE.search(str(i.get("body") or "").replace("\r", ""))
            if v and v.get("kind") and n and n[1] == d["nonce"] and v["head_sha"] == d["head"]:
                said.append((i[stamp], v["block_class"] or "merge"))
    if not said:
        return "no verdict at its head carries its nonce"
    d["verdict_at"], d["word"] = min(said)
    owed = owed_names()
    d["runs"] = [{k: r.get(k) for k in RUN_KEYS} for r in runs if r.get("name") in owed]
    return None


def collect(gh, repo: str, found: "list[dict]", last: int) -> dict:
    kept, unread = [], []
    for d in found:
        if len(kept) == last:
            break
        why = read(gh, repo, d)
        if why:
            unread.append({**d, "why": why})
        else:
            kept.append(d)
    return {"dispatches": kept, "unread": unread, "listed": len(found)}


def judge(d: dict, owed: "list[str]", aliases: dict) -> dict:
    """What the watcher would have done at one dispatch, and each way it disagrees with what happened."""
    red_at = mt.first_owed_red(d["runs"], owed)
    returned = red_at is not None and red_at <= d["verdict_at"]
    row = {**d, "red_at": red_at, "returned": returned, "reds": {}, "why": [], "wrong": False, "saved": 0.0}
    reds_in = lambda runs: {n: c["conclusion"] for n, c in mt.latest_runs(runs).items()  # noqa: E731
                            if n in owed and mt.run_state(c) == "red"}
    if returned:
        stood = dict(mt.replay(d["runs"]))
        row["reds"] = reds_in(stood[red_at])
        cleared = not reds_in(d["runs"])
        early = red_at <= d["at"]
        still = early and bool(reds_in(stood[max(at for at in stood if at <= d["at"])]))
        row["wrong"] = cleared or d["word"] == "merge"
        row["why"] = [w for w, on in (
            ("the reviewer said merge", d["word"] == "merge"),
            ("the red cleared at the same head without a push", cleared),
            ("an owed red was already there at the dispatch", still),
            ("the red had come and cleared before the dispatch", early and not still),
            ("the red is a cancelled run", "cancelled" in row["reds"].values())) if on]
        if not row["wrong"]:
            row["saved"] = (gh_inputs.parse_iso(d["verdict_at"])
                            - gh_inputs.parse_iso(max(red_at, d["at"]))).total_seconds() / 60
    elif aliases.get(d["word"], d["word"]) == "ci-red":
        row["why"] = [f"no owed red by the verdict, which says {d['word']}"]
    return row


def report(data: dict, owed: "list[str]", aliases: dict) -> "list[str]":
    rows = [judge(d, owed, aliases) for d in data["dispatches"]]
    name = lambda d: f"#{d.get('pr', '?')} {d.get('head', '?')[:10]} dispatch={d['at']}"  # noqa: E731
    out = [f"{name(r)} verdict={r['verdict_at']} {r['word']} red={r['red_at'] or '-'} "
           f"{'RETURN' if r['returned'] else 'silent'} saved={r['saved']:.1f}" for r in rows]
    out += [f"{'WRONG' if r['wrong'] else 'DISAGREE'} {name(r)} {r['word']}: {'; '.join(r['why'])}"
            + "".join(f" [{n}: {c}]" for n, c in sorted(r["reds"].items())) for r in rows if r["why"]]
    out += [f"UNREAD {name(u)}: {u['why']}" for u in data["unread"]]
    return out + [f"RESULT {k}={v}" for k, v in (
        ("dispatches_listed", data["listed"]), ("dispatches_replayed", len(rows)), ("unread_replaced", len(data["unread"])),
        ("returns", sum(r["returned"] for r in rows)), ("wrong_returns", sum(r["wrong"] for r in rows)),
        ("dispatches_disagreeing", sum(bool(r["why"]) for r in rows)), ("minutes_saved", f"{sum(r['saved'] for r in rows):.1f}"))]


def self_test() -> int:
    failed = n = 0

    def check(name: str, ok: bool, detail: object = "") -> None:
        nonlocal failed, n
        n, failed = n + 1, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}{'' if ok else f': {detail}'}")

    T = lambda hm: f"2026-12-23T{hm}:00Z"  # noqa: E731
    owed, other = ["tests / fast (3.14)", "tests / closures"], "tests / nightly-status"

    def run(name: str, start: str, end: str, concl: str = "success") -> dict:
        return {"id": 1, "name": name, "status": "completed", "conclusion": concl, "started_at": T(start),
                "completed_at": T(end), "check_suite": {"id": 1}}

    def row(word: str, *extra: dict, at: str = "10:00", verdict: str = "11:00") -> dict:
        d = {"ref": "reviewer-rev-7", "commit": "c" * 40, "at": T(at), "pr": 7, "head": "a" * 40, "nonce": "b" * 32,
             "verdict_at": T(verdict), "word": word, "runs": [run(owed[1], "09:50", "10:05"), *extra]}
        return judge(d, owed, {"tests-red": "ci-red"})

    red = run(owed[0], "09:50", "10:20", "failure")
    r = row("ci-red", red)
    check("an owed red before the verdict returns, right, and saves verdict less red",
          (r["returned"], r["wrong"], r["saved"], r["why"], r["reds"]) == (True, False, 40.0, [], {owed[0]: "failure"}), r)
    r = row("merge", red)
    check("a red the reviewer merged is a wrong return, listed, saving nothing",
          (r["wrong"], r["saved"], r["why"]) == (True, 0.0, ["the reviewer said merge"]), r)
    r = row("ci-red", red, run(owed[0], "10:30", "10:40"))
    check("a red its re-run cleared at the same head is a wrong return, whatever the verdict",
          (r["returned"], r["wrong"], r["why"]) == (True, True, ["the red cleared at the same head without a push"]), r)
    r = row("class-open", red, at="10:30")
    check("a red already there at the dispatch is listed and saves from the dispatch",
          (r["wrong"], r["saved"], r["why"]) == (False, 30.0, ["an owed red was already there at the dispatch"]), r)
    r = row("merge", red, run(owed[0], "10:30", "10:40"), at="10:45")
    check("a red come and gone before the dispatch still returns, and is listed as that", (r["returned"], r["wrong"], r["why"][2:])
          == (True, True, ["the red had come and cleared before the dispatch"]), r)
    r = row("harness", run(owed[0], "09:50", "10:20", "cancelled"))
    check("a cancelled owed run is a red, listed as one", (r["returned"], r["wrong"], r["why"])
          == (True, False, ["the red is a cancelled run"]), r)
    r = row("tests-red", run(owed[0], "09:50", "10:20"))
    check("a verdict that spells ci-red with no owed red is listed",
          (r["returned"], r["why"]) == (False, ["no owed red by the verdict, which says tests-red"]), r)
    r = row("ci-red", red, verdict="10:20")
    check("a red in the verdict's own second returns", (r["returned"], r["saved"]) == (True, 0.0), r)
    r = row("ci-red", red, at="10:20")
    check("a red in the dispatch's own second was already there", (r["returned"], r["why"])
          == (True, ["an owed red was already there at the dispatch"]), r)
    for name, r in (("a green head", row("merge", run(owed[0], "09:50", "10:20"))),
                    ("a red on a check nobody owes", row("merge", run(other, "09:50", "10:20", "failure"))),
                    ("an owed red after the verdict", row("merge", run(owed[0], "10:50", "11:01", "failure")))):
        check(f"null control: {name} returns nothing and disagrees with nothing",
              (r["returned"], r["wrong"], r["why"]) == (False, False, []), r)
    names = owed_names()
    check("the owed set is gate.py's units, less the umbrella, the raise gate and main's nightly grade",
          set(owed) <= set(names) and not {mt.GATE, mt.RAISE_GATE, other} & set(names), names)

    with tempfile.TemporaryDirectory() as tmp:
        tg = gh_inputs._load_module("hpo_throwaway_git", ROOT / "tests/throwaway_git.py")
        env = {**tg.throwaway_git_init(Path(tmp), "-q", "-b", "x"), "GIT_COMMITTER_DATE": T("09:00")}
        git = gh_inputs.GitReader(Path(tmp), run=lambda argv, **k: gh_inputs.subprocess.run(argv, **{**k, "env": env}))
        heads = [c * 40 for c in "1234"]
        for k, (pr, head) in enumerate(zip((1, 2, 3, 4), heads)):
            git.call("checkout", "-q", "--orphan", f"d{pr}")
            env["GIT_COMMITTER_DATE"] = T(f"09:0{k}")
            (Path(tmp) / "PROMPT.md").write_text(
                f"seat for PR #{pr} of o/r, at head {head}. Bus nonce: {str(pr) * 32}. x\n" if pr != 3 else "no head\n")
            for again in ("", "0") if pr == 4 else ("",):  # 4 is fired twice under its one nonce, as the dispatcher re-fires
                (Path(tmp) / "PAYLOAD.json").unlink(missing_ok=True)
                git.call("add", "-A")
                git.call("commit", "-q", "-m", "prompt")
                (Path(tmp) / "PAYLOAD.json").write_text(f"{pr}{again}\n")
                git.call("add", "-A")
                git.call("commit", "-q", "-m", "dispatch")
                env["GIT_COMMITTER_DATE"] = T("09:08")
            git.call("update-ref", f"refs/d/rev-{pr}", "HEAD")
        found = dispatches(git, "refs/d/rev-")
        check("a dispatch is read from its ref, newest first, a re-fired nonce once at its first firing", [(d["ref"], d["at"], d.get("pr")) for d in found]
              == [("rev-4", T("09:03"), 4), ("rev-3", T("09:02"), None), ("rev-2", T("09:01"), 2), ("rev-1", T("09:00"), 1)], found)
        body = lambda pr, nonce=None: f"Fix review: merge {heads[pr - 1]}\n\nbus-nonce: {str(nonce or pr) * 32}\n"  # noqa: E731
        answers = {
            **{f"repos/o/r/commits/{heads[p - 1]}/check-runs?filter=all&per_page=100&page=1":
               {"total_count": 1, "check_runs": [run(owed[0], "09:10", "09:20")]} for p in (1, 2, 4)},
            "repos/o/r/pulls/4/reviews?per_page=100&page=1": [{"submitted_at": T("09:40"), "body": body(4)}],
            "repos/o/r/issues/4/comments?per_page=100&page=1": [{"created_at": T("09:30"), "body": body(4)}],
            "repos/o/r/pulls/2/reviews?per_page=100&page=1": [{"submitted_at": T("09:40"), "body": body(1)}],
            # #2's own head under another nonce, then its nonce at another head: neither is its verdict.
            "repos/o/r/issues/2/comments?per_page=100&page=1": [
                {"created_at": T("09:41"), "body": body(2, 1)}, {"created_at": T("09:42"), "body": body(1, 2)}],
            "repos/o/r/pulls/1/reviews?per_page=100&page=1": [],
            "repos/o/r/issues/1/comments?per_page=100&page=1": [{"created_at": T("09:50"), "body": body(1)}]}
        gh = gh_inputs.GhReader(run=gh_inputs._make_stub_gh(answers), sleep=lambda _s: None)
        data = collect(gh, "o/r", found, 2)
        check("an unread dispatch, or one whose nonce no verdict carries, is replaced by the next older one and named",
              [(d["pr"], d["verdict_at"], d["word"]) for d in data["dispatches"]] == [(4, T("09:30"), "merge"), (1, T("09:50"), "merge")]
              and [(u["ref"], u["why"]) for u in data["unread"]] == [
                  ("rev-3", "its prompt names no pull request, head and nonce"), ("rev-2", "no verdict at its head carries its nonce")], data)
        listing = f"repos/o/r/commits/{'5' * 40}/check-runs?filter=all&per_page=100&page=1"
        unread = lambda answers_: read(gh_inputs.GhReader(  # noqa: E731
            run=gh_inputs._make_stub_gh(answers_), sleep=lambda _s: None), "o/r", {"head": "5" * 40, "pr": 5, "nonce": "5" * 32})
        none, failing = unread({listing: {"total_count": 0, "check_runs": []}}), unread({})
        check("a head with no run and a listing that failed are both unread, and told apart",
              none == "check runs at 555555555555: none recorded"
              and str(failing).startswith("check runs at 555555555555: ") and failing != none, (none, failing))
        lines = report(data, owed, {})
        check("a dispatch with no red prints a dash for it", sum(" red=- silent " in ln for ln in lines) == 2, lines)
        kept = Path(tmp) / "saved.json"
        kept.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()):
            rc = main(["--from", str(kept)])
        check("a saved reading replays whatever its length", rc == 0, rc)
        check("the unread are named and in no total", sum(ln.startswith("UNREAD ") for ln in lines) == 2
              and {"RESULT dispatches_replayed=2", "RESULT unread_replaced=2", "RESULT returns=0"} <= set(lines), lines)
    print(f"r12_early_red_replay self-test: {n} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: "list[str]") -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--last", type=int, default=20)
    ap.add_argument("--refs", default="refs/remotes/origin/dispatch/reviewer-rev-")
    ap.add_argument("--repo", default=gh_inputs.DEFAULT_REPO)
    ap.add_argument("--save", type=Path)
    ap.add_argument("--from", dest="source", type=Path)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.source:
        data = json.loads(a.source.read_text())
    else:
        found = dispatches(gh_inputs.GitReader(ROOT), a.refs)
        data = collect(gh_inputs.GhReader(), a.repo, found, a.last)
        if a.save:
            a.save.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    print("\n".join(report(data, owed_names(), review_strength.verdict_aliases())))
    if len(data["dispatches"]) < a.last and not a.source:
        print(f"r12_early_red_replay: only {len(data['dispatches'])} of the {a.last} asked could be read")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
