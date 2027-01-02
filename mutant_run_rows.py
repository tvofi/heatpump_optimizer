"""R13-NUMBER-DOOR: each new row of the mutation ledger says a mutant is caught; put the mutant in and look.

    python3 mutant_run_rows.py REPO BASE HEAD TREE ROOM [--seed N] [--until HH:MM]

Takes the rows HEAD adds over BASE in a shuffled order, writes the mutated line (from the row's reason) into a copy of TREE's
package under ROOM and runs the group's own rows of tests/guard_pins.py over it in a child process. Prints CAUGHT or NOT SEEN for each.
"""
import argparse
import ast
import contextlib
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ask = argparse.ArgumentParser()
for name in ("repo", "base", "head", "tree", "room"):
    ask.add_argument(name)
ask.add_argument("--seed", type=int, default=13)
ask.add_argument("--until", default="23:59")
got = ask.parse_args()


def git(*args):
    return subprocess.run(["git", "-C", got.repo, *args], check=True, capture_output=True, text=True).stdout


def child(package, tests):
    sys.path[:0] = [f"{tests}/tests/hastub", f"{tests}/tests", f"{package}/custom_components"]
    said, failed, raised = io.StringIO(), 0, ""
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        try:
            import heatpump_optimizer
            assert heatpump_optimizer.__file__.startswith(package), heatpump_optimizer.__file__
            import guard_pins
            for group in ("_r13_number_places_pins", "_r13_number_bounds_pins"):
                failed += sum(not ok for ok in getattr(guard_pins, group)().values())
        except BaseException as err:  # noqa: BLE001 - a mutant that cannot be loaded is caught too
            raised = f"{type(err).__name__}: {err}"
    return failed, raised[:120]


def main():
    rows = [p for p in git("diff", "--name-only", "--diff-filter=A", got.base, got.head, "--", "tests/mutation_ledger/killed_by").split()]
    random.Random(got.seed).shuffle(rows)
    print(len(rows), "rows added", flush=True)
    seen = {"CAUGHT": 0, "NOT SEEN": 0, "NOT PUT IN": 0}
    package = Path(got.room, "custom_components", "heatpump_optimizer").absolute()
    shutil.rmtree(got.room, ignore_errors=True)
    source = Path(got.tree, "custom_components", "heatpump_optimizer").absolute()
    shutil.copytree(source, package, ignore=shutil.ignore_patterns("__pycache__", "www", "translations"))
    for extra in ("translations", "www"):
        if (source / extra).exists():
            os.symlink(source / extra, package / extra)
    for n, row in enumerate([None, *rows]):
        if datetime.now(timezone.utc).strftime("%H:%M") >= got.until:
            break
        file = text = None
        if row:
            r = json.loads(git("show", f"{got.head}:{row}"))
            path, rest = r["anchor"].split(":", 1)
            name, kind, _ = rest.rsplit(" ", 2)
            file = package / Path(path).name
            text = file.read_text()
            new = re.search(r"%s \(`(.*?)`\) took" % kind, r["reason"], re.S)
            old, lines = r["old"], text.split("\n")
            spans = [(node.lineno, node.end_lineno) for node in ast.walk(ast.parse(text))
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name.split(".")[-1]] or [(1, len(lines))]
            at = [i for i, line in enumerate(lines) if line == old and any(a <= i + 1 <= b for a, b in spans)]
            if not new or not at:
                seen["NOT PUT IN"] += 1
                print("NOT PUT IN", r["anchor"], "|", r["reason"][:260], "|", r["old"][:120], flush=True)
                continue
            lines[at[0]] = old[:len(old) - len(old.lstrip())] + new.group(1).strip()
            file.write_text("\n".join(lines))
        out, into = os.pipe()
        pid = os.fork()
        if pid == 0:
            os.close(out)
            os.write(into, json.dumps(child(str(Path(got.room).absolute()), got.tree)).encode())
            os._exit(0)
        os.close(into)
        failed, raised = json.loads(b"".join(iter(lambda: os.read(out, 65536), b"")) or b'[0, "the child died"]')
        os.close(out)
        os.waitpid(pid, 0)
        if file:
            file.write_text(text)
            word = "CAUGHT" if failed or raised else "NOT SEEN"
            seen[word] += 1
            if word != "CAUGHT" or n <= 3:
                print(word, r["anchor"], "|", r["reason"][:260], "|", failed, raised, flush=True)
        else:
            print("no mutant:", failed, "rows fail", raised, flush=True)
            if failed or raised:
                return
    print("RESULT", json.dumps(seen), flush=True)


if __name__ == "__main__":
    main()
