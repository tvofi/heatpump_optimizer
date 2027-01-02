#!/usr/bin/env python3
"""Refuse shell hazards in tools/**/*.sh scripts.

    python3 -I tools/audit/seat/shell_hazard.py --check [--base <ref>] [--head <ref>]
    python3 -I tools/audit/seat/shell_hazard.py --check --all
    python3 -I tools/audit/seat/shell_hazard.py --self-test

WHY. Linux CI cannot see a host-dependent or input-size-dependent shell hazard,
and each reached a later, dearer gate. BSD `wc` pads its count (macOS), so a raw
`wc -l` compared as a string fails only on the operator's seat -- three
`prepr.sh --self-test` failures in round 10 (R10-RCA-PREPR-DARWIN-SELFTEST). A
pipe into an early-exit reader under `pipefail` kills its writer with SIGPIPE
only once the writer outgrows the pipe buffer (R10-RCA-FAMILY-PIPEFAIL-SIGPIPE,
`app_approve.sh`'s carry-tip read). `--base` judges the lines a branch ADDS;
`--all` judges every line of every tracked tools/**/*.sh in the working tree, with
the host-dependent rules (all but early-pipe, whose existing sites are not
repaired).

THE RULES, one per non-comment line:
  wc-compare  a `wc -l|-c|-w` command substitution that nothing normalises
              (`| tr -d ' '`, awk, sed, xargs) and that is compared as a STRING:
              the first argument of `st` or `case`, or either side of `=`,
              `==` or `!=` inside the `[`/`[[` test that holds it. A numeric
              test (`-eq`, `(( ))`, `$(( ))`) is read as a number and passes;
              only the compare holding the substitution is judged, never the
              rest of its line. Repair: `... | wc -l | tr -d ' '`; a compare that
              asserts the raw count on purpose (a stub's own padding) carries
              `# wc-raw: <reason>` on its line. A variable assigned such a count
              in the same file and then compared as a string is refused too.
  wc-stub     a stub script text (a `#!` line) that calls the host's `wc` by
              absolute path without stripping its padding first: its output is
              then the host's formatting plus the stub's, which doubles the
              padding on BSD and none on GNU. Repair: `| tr -d ' '` before the
              stub shapes the count (a stub is host-independent).
  early-pipe  in a file that sets `pipefail`, a pipe into an early-exit reader
              (`grep -q`, `grep -m`, `head`): the reader leaves at its match, the
              writer takes SIGPIPE, the pipeline reads 141. Repair: a
              here-string, `grep -q PAT <<<"$x"`. A line ending `|| true`, or
              carrying `# pipe-small: <reason>` (the writer cannot outgrow a
              pipe buffer), passes.

  sed-inplace `sed -i` with no suffix attached (`sed -i EXPR`, `-Ei`, `-i ''`,
              `--in-place`): GNU and BSD sed disagree on the next word. Repair:
              `sed -i.bak ... && rm -f <file>.bak`.
  home-shim   `HOME=<x>` planted with no `PATH=` in the same prefix (`HOME=x cmd`,
              `env HOME=x cmd`, `export HOME=x; cmd` on one statement): the seat's
              python3 shim resolves its venv under $HOME and exits 127 on the macOS
              seat. It fails closed: the line passes only where the command word
              is in SAFE, or is a function of the same file whose every command
              is. An undefined or variable word, a `bash -c` and a function running
              "$@" are refused. Repair: put the real interpreter's directory first
              on PATH in that prefix, or `# home-ok: <reason>`. Not seen: commands
              on later statements after an `export`.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

WC_SUB = re.compile(r"\$\((?P<in>[^()]*\bwc\s+-[lcw]\b[^()]*)\)")
NORMALISE = re.compile(r"\|\s*(?:tr\s+-d|awk|sed|xargs|cut)\b")
STR_SUBJECT = re.compile(r"""\b(?:st|case)\s+['"]?$""")
TEST_OPEN = re.compile(r"(?:^|\s)\[\[?\s")
STR_OP_AFTER = re.compile(r"""^['"]?\s+(?:==?|!=)\s""")
STR_OP_BEFORE = re.compile(r"""\s(?:==?|!=)\s+['"]?$""")
STUB_WC = re.compile(r"#!/bin/(?:ba)?sh[^\n]*?/usr/bin/wc\b")
EARLY = re.compile(r"\|\s*(?:grep\s+(?:-[A-Za-z]*[qm]\w*|--quiet\b|--max-count\b)|head\b)")
PIPEFAIL = re.compile(r"^\s*[^#\n]*\bset\b[^#\n]*(?:-[A-Za-z]*o\s+pipefail|pipefail)", re.M)
RAW = re.compile(r"#\s*wc-raw:\s*\S")
SMALL = re.compile(r"#\s*pipe-small:\s*\S")
DRAINED = re.compile(r"\|\|\s*true\b")
HOME_OK = re.compile(r"#\s*home-ok:\s*\S")
WC_ASSIGN = re.compile(r"(?:^|[\s;&|({])([A-Za-z_]\w*)=(\"?\$\([^()]*(?:\([^()]*\)[^()]*)*\)\"?)?")
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^[ \t]*\2[ \t]*$", re.S | re.M)
ASSIGN = re.compile(r"([A-Za-z_]\w*)\+?=")
FUNC = re.compile(r"^(\s*)(?:function\s+)?([A-Za-z_]\w*)\s*\(\)\s*[{(](.*)$")
QUOTED = re.compile(r"""'[^']*'|"(?:\\.|[^"\\])*"|(?<!\S)#.*""")
OPENS = re.compile(r"(?<![^\s;&|()])\{(?![^\s;&|()])")
CLOSES = re.compile(r"(?<![^\s;&|()])\}(?![^\s;&|()])")
# Command words that start no python and no shell: builtins, then the externals the tree plants HOME before.
SAFE = frozenset({":", "[", "[[", "test", "true", "false", "cd", "echo", "printf", "local", "return", "exit",
                  "cat", "git", "grep", "mkdir"})
KEYWORDS = frozenset({"{", "}", "!", "if", "then", "elif", "else", "fi", "while", "until", "do", "done"})
HOST_RULES = ("wc-compare", "wc-stub", "sed-inplace", "home-shim")


def commands(text: str) -> list[list[str]]:
    """The simple commands of a script, each a list of words: split at
    `; & | ( )` and a line's end, quoted text kept inside its word, `$( )` and
    backticks read as commands of their own."""
    return _parsed(text, False)[0]


def piped(script: str, pipefail: bool = False) -> list[tuple[str, bool]]:
    """(program, whether `pipefail` is on there) for each command of a script whose output goes down a pipe;
    `pipefail` is how the shell starts, a `set` command moves it, and a subshell's own ends with it. The program is
    the command word: no assignment, `env`, `timeout` or keyword before it, and '' for a group or a loop."""
    return [(command_of(words)[1], on) for words, on in _parsed(HEREDOC.sub(r"\3", script), pipefail)[1]]


def _parsed(text: str, pipefail: bool) -> tuple[list[list[str]], list[tuple[list[str], bool]]]:
    """(the commands, those a `|` follows with the state of `pipefail` there)."""
    out: list[list[str]] = []
    pipes: list[tuple[list[str], bool]] = []

    def scan(i: int, closer: str) -> int:
        nonlocal pipefail
        words: list[str] = []
        out.append(words)
        word, target = None, False
        chain: list[tuple[list[str], bool]] = []    # the pipeline being read
        outside = pipefail

        def option():
            nonlocal pipefail
            if words[:1] == ["set"]:
                for flag, name in zip(words[1:], words[2:]):
                    if name == "pipefail" and re.fullmatch(r"[-+][A-Za-z]*o", flag):
                        pipefail = flag[0] == "-"

        def take():
            nonlocal word, target
            if word is not None and not target:
                words.append(word)
            if word is not None:
                word, target = None, False

        while i < len(text):
            c = text[i]
            if c == closer:
                break
            if c == "|" and i and text[i - 1] == ">":    # `>|`, a redirection
                i += 1
                continue
            if c in " \t\n;&|()<>" and not (c == "&" and i and text[i - 1] in "<>"):
                redirect = c in "<>" or (c == "&" and text[i + 1:i + 2] == ">")
                if redirect and word is not None and word.isdigit():
                    word = None
                take()
                target = target or redirect
                if c in "\n;&|()" and not redirect:
                    target = False
                    option()
                    if c == "|" and "|" not in (text[i - 1:i], text[i + 1:i + 2]):
                        chain.append((words, pipefail))
                    elif c == ")":    # opened by nothing: the patterns of a case arm
                        chain.clear()
                    elif c != "(":
                        pipes.extend(chain)
                        chain.clear()
                    if c == "(":
                        i = scan(i + 1, ")")
                    words = []
                    out.append(words)
                i += 1
                continue
            if c == "#" and word is None:
                end = text.find("\n", i)
                i = len(text) if end < 0 else end
                continue
            if text.startswith("\\\n", i):
                i += 2
                continue
            start = i
            if c == "\\":
                i += 2
            elif c == "'":
                end = text.find("'", i + 1)
                i = len(text) if end < 0 else end + 1
            elif c == '"':
                i += 1
                while i < len(text) and text[i] != '"':
                    if text[i] == "\\":
                        i += 2
                    elif text.startswith("$(", i):
                        i = scan(i + 2, ")") + 1
                    else:
                        i += 1
                i += 1
            elif text.startswith("$(", i):
                i = scan(i + 2, ")") + 1
            elif text.startswith("${", i):
                end = text.find("}", i)
                i = len(text) if end < 0 else end + 1
            elif c == "`" and closer != "`":
                i = scan(i + 1, "`") + 1
            else:
                i += 1
            word = (word or "") + text[start:i]
        take()
        option()
        pipes.extend(chain)
        if closer:
            pipefail = outside
        return i

    scan(0, "")
    return [c for c in out if c], pipes


def statements(text: str):
    """(first line number, [line numbers], text) per logical line, `\\` joined."""
    nums, buf = [], ""
    for n, line in enumerate(text.splitlines(), 1):
        if not nums and line.lstrip().startswith("#"):
            continue
        nums.append(n)
        if (len(line) - len(line.rstrip("\\"))) % 2:
            buf += line[:-1] + " "
            continue
        yield nums[0], nums, buf + line
        nums, buf = [], ""
    if nums:
        yield nums[0], nums, buf


def function_bodies(text: str) -> dict[str, str]:
    """name -> body of each function of this file, to the brace (or `)`) that closes it;
    one never found to close runs to the end of the file."""
    lines = text.splitlines()
    bodies = {}
    for k, line in enumerate(lines):
        m = FUNC.match(line)
        if not m:
            continue
        indent, name, rest = m.groups()
        paren = line[:m.start(3)].endswith("(")
        depth, j = 0, k
        while True:
            bare = QUOTED.sub("_", lines[j])
            depth += len(OPENS.findall(bare)) - len(CLOSES.findall(bare))
            closed = (re.search(r"\)\s*$" if j == k else rf"^{indent}\)", bare) if paren else depth <= 0)
            if closed or j + 1 == len(lines):
                break
            j += 1
        bodies[name] = "\n".join([rest, *lines[k + 1:j + 1]])
    return bodies


def safe_functions(bodies: dict[str, str]) -> set[str]:
    """The functions whose every command word is in SAFE or is itself such a function."""
    used = {name: {command_of(words)[1] for _, _, stmt in statements(body) for words in commands(stmt)}
            for name, body in bodies.items()}
    safe: set[str] = set()
    while True:
        more = {n for n, cmds in used.items() if n not in safe
                and all(starts_no_python(c, bodies, safe | {n}) for c in cmds)}
        if not more:
            return safe
        safe |= more


def starts_no_python(cmd: str, bodies: dict[str, str], safe: set[str]) -> bool:
    """Whether a command word resolves to something that starts no python; unresolved is no."""
    if not cmd:
        return True
    if cmd in bodies:
        return cmd in safe
    return "$" not in cmd and cmd.rsplit("/", 1)[-1] in SAFE


def command_of(words: list[str]) -> tuple[set[str], str, bool]:
    """(names assigned in the prefix, command word, whether it is an `export`)."""
    names: set[str] = set()
    i, env, export = 0, False, False
    while i < len(words):
        w = words[i]
        m = ASSIGN.match(w)
        if m:
            names.add(m.group(1))
        elif w == "env":
            env = True
        elif env and w in ("-u", "-C"):
            i += 1
        elif w == "export" and not names:
            export = True
        elif w in KEYWORDS or w in ("exec", "command", "nohup") or ((env or export) and w.startswith("-")):
            pass
        elif w in ("timeout", "gtimeout"):
            i += 1
        else:
            return names, w.strip("\"'"), export
        i += 1
    return names, "", export


def plants_home(text: str, bodies: dict[str, str], safe: set[str]) -> bool:
    """Whether a logical line plants HOME, with no PATH=, for a command not known to start no python."""
    exported = False
    for words in commands(text):
        names, cmd, export = command_of(words)
        if export:
            exported = exported or ("HOME" in names and "PATH" not in names)
            continue
        if "PATH" in names or not ("HOME" in names or exported):
            continue
        if not starts_no_python(cmd, bodies, safe):
            return True
    return False


def sed_inplace(text: str) -> bool:
    """Whether a logical line runs `sed` with an in-place flag that has no suffix attached."""
    for words in commands(text):
        at = next((i for i, w in enumerate(words) if w.rsplit("/", 1)[-1] == "sed"), None)
        if at is None:
            continue
        rest = iter(words[at + 1:])
        for w in rest:
            if w == "--":
                break
            if w.startswith("--in-place") or re.fullmatch(r"-[nErsuz]*i", w):
                return True
            if w in ("-e", "-f"):
                next(rest, None)
    return False


def wc_variables(text: str, lines: set[int] | None) -> list[tuple[int, str, str]]:
    """Lines comparing, as a string, a variable this file assigned from a raw wc."""
    raw: dict[str, int] = {}
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        for name, at in raw.items():
            if lines is not None and n not in lines and at not in lines:
                continue
            if not RAW.search(line) and any(
                    string_compared(line, m) for m in re.finditer(rf"\$(?:{name}\b|\{{{name}\}})", line)):
                out.append((n, "wc-compare", line.strip()))
                break
        for m in WC_ASSIGN.finditer(line):
            name, value = m.group(1), m.group(2) or ""
            sub = WC_SUB.search(value)
            if sub and not NORMALISE.search(sub.group("in")) and not RAW.search(line):
                raw[name] = n
            else:
                raw.pop(name, None)
    return out


def string_compared(line: str, m: re.Match) -> bool:
    """Whether the substitution `m` is itself an operand of a string compare: `st`'s or `case`'s
    subject, or a side of `=`/`==`/`!=` inside the `[`/`[[` test that holds it. A numeric
    operator, an arithmetic context or a compare elsewhere on the line does not count."""
    pre, post = line[:m.start()], line[m.end():]
    if STR_SUBJECT.search(pre):
        return True
    opener = None
    for opener in TEST_OPEN.finditer(pre):
        pass
    if opener is None or "]" in pre[opener.end():]:
        return False
    return bool(STR_OP_AFTER.search(post) or STR_OP_BEFORE.search(pre))


def hazards(text: str, lines: set[int] | None = None,
            only: tuple[str, ...] | None = None) -> list[tuple[int, str, str]]:
    """(line number, rule, line) per refused line of one script; `lines` restricts to those numbers."""
    pipefail = bool(PIPEFAIL.search(text))
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if (lines is not None and n not in lines) or line.lstrip().startswith("#"):
            continue
        for m in WC_SUB.finditer(line):
            if NORMALISE.search(m.group("in")) or RAW.search(line):
                continue
            if string_compared(line, m):
                out.append((n, "wc-compare", line.strip()))
                break
        if STUB_WC.search(line) and not re.search(r"\|\s*tr\s+-d", line):
            out.append((n, "wc-stub", line.strip()))
        if pipefail and EARLY.search(line) and not DRAINED.search(line) and not SMALL.search(line):
            out.append((n, "early-pipe", line.strip()))
    bodies = function_bodies(text)
    safe = safe_functions(bodies)
    physical = text.splitlines()
    for first, nums, stmt in statements(text):
        if lines is not None and not lines.intersection(nums):
            continue
        at = next((n for n in nums if "HOME=" in physical[n - 1]), first)
        if "HOME=" in stmt and not any(HOME_OK.search(physical[n - 1]) for n in nums) and plants_home(stmt, bodies, safe):
            out.append((at, "home-shim", physical[at - 1].strip()))
        if "sed" in stmt and sed_inplace(stmt):
            at = next((n for n in nums if "sed" in physical[n - 1]), first)
            out.append((at, "sed-inplace", physical[at - 1].strip()))
    seen = {(n, r) for n, r, _ in out}
    out += [h for h in wc_variables(text, lines) if h[:2] not in seen]
    return sorted((h for h in out if only is None or h[1] in only), key=lambda h: h[0])


REPAIR = {
    "wc-compare": "strip the count: `| wc -l | tr -d ' '` (BSD wc pads, so a raw string compare fails on macOS)",
    "wc-stub": "strip the host wc's padding (`| tr -d ' '`) before the stub shapes its count",
    "sed-inplace": "attach a suffix and remove the backup: `sed -i.bak ... \"$f\" && rm -f \"$f.bak\"`",
    "home-shim": "give the same prefix a PATH= holding the real python3's directory first, or mark `# home-ok: <why>`",
    "early-pipe": "feed the reader a here-string (`grep -q PAT <<<\"$x\"`), or mark `# pipe-small: <why>`",
}


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True, stderr=subprocess.DEVNULL)


def added_lines(diff: str) -> dict[str, set[int]]:
    """path -> new-side line numbers a `git diff -U0` adds."""
    out: dict[str, set[int]] = {}
    path = None
    for ln in diff.splitlines():
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
        elif ln.startswith("@@") and path:
            m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", ln)
            if m:
                a, c = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
                out.setdefault(path, set()).update(range(a, a + c))
    return out


def scan(base: str, head: str = "HEAD") -> list[str]:
    """`path:line: rule: text -- repair` per refused added line in tools/**/*.sh, base...head."""
    diff = _git("diff", "-U0", "--no-renames", "--diff-filter=AM", f"{base}...{head}",
                "--", ":(glob)tools/**/*.sh")
    res = []
    for path, nums in sorted(added_lines(diff).items()):
        for n, rule, text in hazards(_git("show", f"{head}:{path}"), nums):
            res.append(f"{path}:{n}: {rule}: {text} -- {REPAIR[rule]}")
    return res


def scan_all() -> list[str]:
    """The host-dependent rules over every line of every tracked tools/**/*.sh in the working tree."""
    top = _git("rev-parse", "--show-toplevel").strip()
    res = []
    for path in _git("-C", top, "ls-files", "-z", "--", ":(glob)tools/**/*.sh").split("\0"):
        file = os.path.join(top, path)
        if not path or not os.path.isfile(file):
            continue
        with open(file, encoding="utf-8", errors="replace") as fh:
            for n, rule, text in hazards(fh.read(), only=HOST_RULES):
                res.append(f"{path}:{n}: {rule}: {text} -- {REPAIR[rule]}")
    return res


def self_test() -> int:
    fails, seen = [], []

    def st(got, want, name):
        seen.append(name)
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    def rules(text):
        return [r for _, r, _ in hazards(text)]

    pf = "#!/bin/bash\nset -uo pipefail\n"
    # wc-compare: the line #3455 (003f89cf9c) added, which reached the macOS seat red.
    raw = 'st "$(mg status --porcelain | wc -l)" 0 "and the in-place run leaves the work tree clean"\n'
    st(rules(raw), ["wc-compare"], "the raw wc string compare #3455 added is refused")
    st(rules(raw.replace("wc -l)", "wc -l | tr -d ' ')")), [], "the stripped compare passes (null)")
    st(rules('[ "$(wc -l <"$f")" = 3 ] || x\n'), ["wc-compare"], "a bracket string compare of a raw wc is refused")
    st(rules('[ "$(wc -l <"$f" | tr -d " ")" = 3 ] || x\n'), [], "a stripped bracket compare passes (null)")
    st(rules('[ "$(wc -l <"$f")" -eq 3 ] || x\n'), [], "a numeric test reads a number, not a string (null)")
    # The exemption is the compare that holds the substitution, never the line (verdict/3639).
    st(rules('[ "$(wc -l <f)" -eq 3 ] || [ "$a" = b ]\n'), [],
       "a numeric compare of wc beside an unrelated string compare passes (null)")
    st(rules('st "$(a | wc -l)" 0 m && [ $n -eq 0 ]\n'), ["wc-compare"],
       "a numeric test elsewhere on the line does not excuse an st compare")
    st(rules('[ "$(wc -l <f)" = 3 ] || exit $((1))\n'), ["wc-compare"],
       "an arithmetic expansion elsewhere on the line does not excuse a bracket compare")
    st(rules('[ 3 = "$(wc -l <f)" ]\n'), ["wc-compare"], "a raw wc on the right of = is refused")
    st(rules('[ "$(wc -l <f)" != 3 ]\n'), ["wc-compare"], "!= is a string compare")
    st(rules('[[ $(wc -l <f) == 3 ]]\n'), ["wc-compare"], "[[ == ]] is a string compare")
    st(rules('[ "$a" = b ] && [ "$(wc -l <f)" = 3 ]\n'), ["wc-compare"],
       "a closed test before the compare does not hide it: the test holding the substitution is the last opener")
    st(rules('case "$(wc -l <f)" in 3) x;; esac\n'), ["wc-compare"], "a case subject is a string compare")
    st(rules('(( $(wc -l <f) == 3 ))\n'), [], "an arithmetic == reads a number (null)")
    st(rules('n=$(( $(wc -l <f) + 1 ))\n'), [], "an arithmetic expansion reads a number (null)")
    st(rules('[ -n "$x" ] && echo "$(wc -l <f)" = 3\n'), [], "an = outside any test bracket is no compare (null)")
    # A generated spelling corpus: bracket x quoting x side x operator x unrelated tail.
    corpus = bad = 0
    for o, c in (("[", "]"), ("[[", "]]")):
        for q in ('"', ""):
            sub = f"{q}$(wc -l <f){q}"
            for op in ("=", "==", "!=", "-eq", "-ne", "-lt", "-gt", "-le", "-ge"):
                for tail in ("", " && [ $n -eq 0 ]", " || exit $((1))", " || [ \"$a\" = b ]"):
                    for text in (f"{o} {sub} {op} 3 {c}{tail}\n", f"{o} 3 {op} {sub} {c}{tail}\n"):
                        corpus += 1
                        want = ["wc-compare"] if op in ("=", "==", "!=") else []
                        if rules(text) != want:
                            bad += 1
                            st(rules(text), want, f"corpus: {text.strip()}")
    st((corpus, bad), (288, 0), "the spelling corpus is judged by the compare holding the substitution")
    st(rules('n=$(wc -l <"$f")\n'), [], "a bare assignment is not a compare (null)")
    st(rules(raw.rstrip() + "  # wc-raw: asserts the stub's padding\n"), [], "a wc-raw reason passes (null)")
    st(rules(raw.rstrip() + "  # wc-raw:\n"), ["wc-compare"], "a wc-raw marker with no reason does not excuse")
    st(rules('# st "$(a | wc -l)" 0 x\n'), [], "a comment line is skipped (null)")
    st(rules('st "$(printf x | wc -c | awk \'{print $1}\')" 1 x\n'), [], "an awk-normalised count passes (null)")
    # wc-stub: 1386441425's padding stub, which doubled BSD wc's own padding.
    stub = """PW=$(mktemp -d); printf '#!/bin/sh\\n/usr/bin/wc "$@" | sed "s/^/       /"\\n' > "$PW/wc"\n"""
    st(rules(stub), ["wc-stub"], "the stub that pads a host wc's already padded count is refused")
    st(rules("""printf '#!/bin/sh\\nn=$(/usr/bin/wc "$@" | tr -d " ")\\nprintf "%%8s\\\\n" "$n"\\n' > "$PW/wc"\n"""), [],
       "c8780ea33d's stub, which strips before it pads, passes (null)")
    st(rules('/usr/bin/wc -l <x\n'), [], "an absolute wc outside a stub text is not a stub (null)")
    # early-pipe: the carry-tip read cb803e9eed^ had in app_approve.sh.
    pipe = '  printf \'%s\\n\' "$heads" | grep -q "^$h[[:space:]]refs/heads/" || ours=0\n'
    st(rules(pf + pipe), ["early-pipe"], "printf | grep -q under pipefail is refused")
    st(rules(pf + '  grep -q "^$h[[:space:]]refs/heads/" <<<"$heads" || ours=0\n'), [],
       "the here-string that fixed it passes (null)")
    st(rules("#!/bin/bash\nset -u\n" + pipe), [], "a file without pipefail has no SIGPIPE status (null)")
    st(rules(pf + 'x | grep -q y || true\n'), [], "a drained pipe passes (null)")
    st(rules(pf + 'x | grep -q y  # pipe-small: one line\n'), [], "a pipe-small reason passes (null)")
    st(rules(pf + 'x | grep -q y  # pipe-small:\n'), ["early-pipe"], "a marker with no reason does not excuse")
    st(rules(pf + 'x | head -1\n'), ["early-pipe"], "head is an early-exit reader")
    st(rules(pf + 'x | grep -m1 y\n'), ["early-pipe"], "grep -m is an early-exit reader")
    st(rules(pf + 'x | grep -c y\n'), [], "a reader that reads to the end passes (null)")
    st(rules("#!/bin/bash\nset -o errexit -o pipefail\nx | grep -q y\n"), ["early-pipe"], "long-form pipefail counts")
    st(rules(pf + '# x | grep -q y\n'), [], "a comment passes (null)")
    # wc-compare through a variable.
    st(rules('n=$(wc -l <"$f")\n[ "$n" = 3 ] || x\n'), ["wc-compare"], "a raw count assigned then string-compared is refused")
    st(rules('local n="$(wc -l <"$f")"\nst "${n}" 3 m\n'), ["wc-compare"], "a braced operand of st is refused")
    st(rules('n=$(wc -l <"$f" | tr -d " ")\n[ "$n" = 3 ]\n'), [], "a stripped assignment passes (null)")
    st(rules('n=$(wc -l <"$f")\n[ "$n" -eq 3 ]\n[ "$((n + 1))" = 4 ]\n'), [], "a numeric use of the variable passes (null)")
    st(rules('n=$(wc -l <"$f")\nn=3\n[ "$n" = 3 ]\n'), [], "a reassigned variable is no longer a raw count (null)")
    # home-shim: the line 89daf6c7398d^ had in prepr.sh, and its repair.
    body = 'body_privacy_line() { python3 -I x.py "$1"; }\n'
    pre = 'got=$(HOME=$pfh USER=exampleuser body_privacy_line "$WB/priv-bad.md"); r=$?\n'
    st(rules(body + pre), ["home-shim"], "the planted-HOME privacy arm 89daf6c7398d repaired is refused")
    st(rules(pre), ["home-shim"], "and alone, its command defined nowhere in the file: unresolved is refused")
    st(rules(body + pre.replace("body_priv", "PATH=$pfp body_priv", 1)), [], "its repair, PATH= in the prefix, passes (null)")
    st(rules(body + pre.rstrip() + "  # home-ok: the shim keeps its root\n"), [], "a home-ok reason passes (null)")
    st(rules(body + pre.rstrip() + "  # home-ok:\n"), ["home-shim"], "a home-ok marker with no reason does not excuse")
    st(rules('wrap() {\n  body_privacy_line "$1"\n}\n' + body + 'HOME=/x wrap f\n'), ["home-shim"],
       "a function calling one that names python3 is reached")
    st(rules('f() { grep x "$1"; }\nHOME=/x f y\nHOME=/x git status >/dev/null 2>&1\n'), [],
       "a listed external, and a function of listed commands, pass (null)")
    st(rules('g() {\n  [ -n "$1" ] || { echo no; return 1; }\n  cat "$1" 2>/dev/null\n}\nf() (\n  g x\n)\nHOME=/x f\n'), [],
       "nested braces, a `(` body and a safe callee resolve (null)")
    st(rules('f() {\n  [ x ] || { echo; return 1; }\n  python3 a\n}\nHOME=/x f\n'), ["home-shim"],
       "a brace closed inside a body does not end it")
    st(rules('f() {\n  awk "x"\n  echo {\n}\nHOME=/x f\n'), ["home-shim"], "a body that never closes is read to the end")
    st(rules('f() {\n  git status\n}\npython3 a\nHOME=/x f\n'), [], "the body ends at its closing brace (null)")
    for text, name in (('HOME=/x "$s" -c 1\n', "a variable command word"),
                       ('HOME=/x $W/git status\n', "a variable path ending in a listed name"),
                       ('HOME=/x nosuch a\n', "an undefined command word"),
                       ('HOME=/x bash -c "git status"\n', "a quoted bash -c"),
                       ('run() { "$@"; }\nHOME=/x run git\n', 'a function running "$@"'),
                       ('run() { ( cd d && "$1" ); }\nHOME=/x run git\n', 'a function running "$1"'),
                       ('git() { python3 a; }\nHOME=/x git status\n', "a function shadowing a listed name"),
                       ('f() { g; }\ng() { h; }\nh() { python3 a; }\nHOME=/x f\n', "a chain ending in python3"),
                       ('( export HOME=/x; cd d; run "$2" )\n', "export HOME= then an unresolved command"),
                       ('export HOME=/x && python3 a\n', "export HOME= then python3"),
                       ('HOME=/x timeout 5 nosuch\n', "a command behind timeout"),
                       ('HOME=/x env -u A nosuch\n', "a command behind env"),
                       ('HOME=/x >log nosuch\n', "a command behind a redirection")):
        st(rules(text), ["home-shim"], f"refused: {name}")
    for text, name in (('HOME=/x git log | python3 a\n', "a later pipe member carries no prefix"),
                       ('export HOME=/x PATH=/y; python3 a\n', "an export with PATH="),
                       ('export HOME=/x; mkdir d\n', "an export before a listed command"),
                       ('HOME=/x 2>/dev/null git status\n', "a redirected listed command")):
        st(rules(text), [], f"passes: {name} (null)")
    st(rules('run() {\n  env X=1 python3 a\n}\n  HOME=$W run a \\\n    b\n'), ["home-shim"], "a multi-line function body is read")
    st(rules('HOME=$W FOO=1 \\\n  bash "$s"  # c\n'), ["home-shim"], "a continued statement is one prefix")
    st(rules('HOME=$W \\\n  PATH=$p bash "$s"\n'), [], "PATH= on a continuation line is in the prefix (null)")
    corpus = bad = 0
    for lead in ("", "got=$(", "( cd d && ", 'st "$(', "x; ", "if ", "! ", "a | "):
        for how in ("HOME=$h ", "HOME=\"$h\" ", "export HOME=$h; ", "env HOME=$h ", "env -i HOME=\"$(mktemp -d)\" ",
                    "A=1 HOME=$h B='x y' ", "HOME=$h timeout 5 "):
            for cmd, refused in (("python3 -I a.py", True), ("pip install x", True), ("bash \"$s\"", True),
                                 ("sh s.sh", True), ("/usr/bin/python3 a", True), ("\"$s\" -c 1", True),
                                 ("nosuch_fn a", True), ("bash -c 'git x'", True), ("git status", False),
                                 ("/bin/cat f", False), ("mkdir -p d", False)):
                if how.startswith("export") and lead in ("if ", "! ", "a | "):
                    continue
                tail = {"got=$(": ")", "( cd d && ": " )", 'st "$(': ')" 0 m'}.get(lead, "")
                corpus += 1
                for text, want in ((f"{lead}{how}{cmd}{tail}\n", ["home-shim"] if refused else []),
                                   (f"{lead}{how.replace('HOME=', 'PATH=$p HOME=')}{cmd}{tail}\n", [])):
                    if rules(text) != want:
                        bad += 1
                        st(rules(text), want, f"HOME corpus: {text.strip()}")
    st((corpus, bad), (583, 0), "the HOME= spelling corpus")
    # sed-inplace.
    st(rules('sed -i \'s/a/b/\' f\n'), ["sed-inplace"], "GNU sed -i EXPR is refused")
    st(rules('sed -i.bak \'s/a/b/\' f && rm -f f.bak\n'), [], "an attached suffix passes (null)")
    corpus = bad = 0
    for lead in ("", "[ x ] || ", "x=$(", "find . | xargs ", "( cd d && ", "/usr/bin/"):
        for flags, refused in (("-i", True), ("-i -e", True), ("-i ''", True), ("-Ei", True), ("-i -E", True),
                               ("-n -i", True), ("-ni", True), ("-e p -i", True), ("-E -i", True),
                               ("--in-place", True), ("--in-place=.bak", True), ("-i.bak", False),
                               ("-Ei.bak", False), ("-i~", False), ("-n", False), ("-E -e ' -i '", False),
                               ("' -i '", False)):
            text = f"{lead}sed {flags} 's/a/b/' f" + (")" if "(" in lead else "") + "\n"
            corpus += 1
            want = ["sed-inplace"] if refused else []
            if rules(text) != want:
                bad += 1
                st(rules(text), want, f"sed corpus: {text.strip()}")
    st((corpus, bad), (102, 0), "the sed flag spelling corpus")
    st(rules('echo "use sed -i here"\n# sed -i x f\n'), [], "a message or a comment is no sed command (null)")
    # One arm per alternative (each was a surviving hand mutant).
    for flag in ("-c", "-w"):
        st(rules(f'[ "$(wc {flag} <f)" = 3 ]\n'), ["wc-compare"], f"a raw wc {flag} compare is refused")
    for via in ("sed s/x/y/", "xargs", "cut -c1"):
        st(rules(f'[ "$(wc -l <f | {via})" = 3 ]\n'), [], f"a count normalised by {via} passes (null)")
    st(rules("printf '#!/bin/bash\\n/usr/bin/wc x\\n' > w\n"), ["wc-stub"], "a bash stub is a stub")
    for reader in ("grep --quiet y", "grep --max-count=1 y"):
        st(rules(pf + f"x | {reader}\n"), ["early-pipe"], f"{reader} is an early-exit reader")
    for word in (":", "[", "[[", "test", "true", "false", "cd", "echo", "printf", "local", "return", "exit",
                 "cat", "git", "grep", "mkdir"):
        st(rules(f"HOME=/x {word} a\n"), [], f"the listed command word {word} passes (null)")
    for text, name in (('f() {\n  if true; then echo; elif false; then echo; else echo; fi\n  while false; do echo; done\n'
                        '  until true; do echo; done\n  ! false\n}\nHOME=/x f\n', "every keyword before a listed command"),
                       ('export A=1; nosuch HOME=x\n', "an export of no HOME"),
                       ('f() { git x; f; }\nHOME=/x f\n', "a recursive function of listed commands"),
                       ('f() {\n  echo "a { b"\n}\npython3 a\nHOME=/x f\n', "a quoted brace is no brace"),
                       ('HOME=/x gtimeout 5 git x\n', "gtimeout before a listed command"),
                       ('sed -e -i f\n', "-e takes the next word"),
                       ('sed -f -i x\n', "-f takes the next word"),
                       ('sed -- -i x\n', "a word after -- is no flag"),
                       ('n=$(wc -l <f)  # wc-raw: why\n[ "$n" = 3 ]\n', "a wc-raw reason on the assignment"),
                       ('n=$(wc -l <f)\n[ "$n" = 3 ]  # wc-raw: why\n', "a wc-raw reason on the compare"),
                       ('# n=$(wc -l <f)\n[ "$n" = 3 ]\n', "a commented-out assignment")):
        st(rules(text), [], f"passes: {name} (null)")
    for text, name in (('f() (\n  python3 a\n)\nHOME=/x f\n', "a `(` body is read to its `)`"),
                       ('f() {\n  echo\n  echo\n  echo\n  python3 a\n}\nHOME=/x f\n', "a long body is read whole"),
                       ('HOME=/x env -u git nosuch\n', "env -u takes the next word"),
                       ('HOME=/x env -C git nosuch\n', "env -C takes the next word"),
                       ('diff <(git x); HOME=/x nosuch\n', "a redirection ends at a separator"),
                       ('HOME=$(mktemp -d) nosuch\n', "a substituted HOME value keeps its command"),
                       ('x=`HOME=/x nosuch`\n', "a backtick substitution is a command"),
                       ('# see \\\nHOME=/x nosuch\n', "a comment's trailing backslash joins nothing")):
        st(rules(text), ["home-shim"], f"refused: {name}")
    for flag in ("-ri", "-si", "-ui", "-zi"):
        st(rules(f"sed {flag} p f\n"), ["sed-inplace"], f"sed {flag} is refused")
    def at(text, *nums):
        return [(n, r) for n, r, _ in hazards(text, set(nums))]

    st(at('x\nHOME=/x nosuch\n', 1), [], "a planted HOME on a line not judged is not reported (null)")
    two = 'n=$(wc -l <f)\n[ "$n" = 3 ]\nx\n'
    st((at(two, 1), at(two, 2), at(two, 3)), ([(2, "wc-compare")], [(2, "wc-compare")], []),
       "a variable compare is judged when its assignment or itself is added")
    st(at('n=$(wc -l <f)\n[ "$(wc -l <g)" = "$n" ]\n', 1, 2), [(2, "wc-compare")], "one line is reported once")
    # The diff scope, over a scratch repository: only added lines of tools/**/*.sh.
    import tempfile
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory() as d:
        env = throwaway_git_init(d, "-q")
        root = Path(d)
        (root / "tools/sub").mkdir(parents=True)
        old = pf + 'old | grep -q y\n'
        (root / "tools/a.sh").write_text(old)

        def run(*a):
            return subprocess.run(a, cwd=d, env=env, capture_output=True, text=True, check=True).stdout

        run("git", "add", "-A")
        run("git", "commit", "-qm", "base")
        run("git", "branch", "-M", "main")
        run("git", "checkout", "-qb", "b")
        (root / "tools/a.sh").write_text(old + 'new | grep -q y\n')
        (root / "tools/sub/b.sh").write_text(pf + raw)
        (root / "tools/c.py").write_text("x | grep -q y\n")
        (root / "d.sh").write_text(pf + "x | grep -q y\n")
        run("git", "add", "-A")
        run("git", "commit", "-qm", "branch")
        res = subprocess.run([sys.executable, "-I", __file__, "--check", "--base", "main"], cwd=d, env=env,
                             capture_output=True, text=True)
        got = [x.split(" -- ")[0] for x in res.stdout.splitlines()]
        st((res.returncode, got), (1, ["tools/a.sh:4: early-pipe: new | grep -q y",
                                       "tools/sub/b.sh:3: wc-compare: " + raw.strip()]),
           "--check names the added hazards in nested tools/**/*.sh only: not the old line, a .py or a root .sh")
        def whole():
            res = subprocess.run([sys.executable, "-I", __file__, "--check", "--all"], cwd=root / "tools", env=env,
                                 capture_output=True, text=True)
            return res.returncode, [x.split(" -- ")[0] for x in res.stdout.splitlines()]

        run("git", "checkout", "-q", "main")
        (root / "tools/a.sh").write_text(old + "sed -i s/a/b/ f\n")
        (root / "d.sh").write_text("sed -i s/a/b/ f\n")
        (root / "tools/untracked.sh").write_text("sed -i s/a/b/ f\n")
        run("git", "add", "tools/a.sh", "d.sh")
        run("git", "commit", "-qm", "old hazard")
        st(subprocess.run([sys.executable, "-I", __file__, "--check", "--base", "main"], cwd=d, env=env,
                          capture_output=True).returncode, 0, "--base does not judge a line already on main")
        st(whole(), (1, ["tools/a.sh:4: sed-inplace: sed -i s/a/b/ f"]),
           "--check --all names the old line: not early-pipe, an untracked file or one outside tools/")
        stub = """printf '#!/bin/sh\\n/usr/bin/wc x\\n' > w"""
        (root / "tools/a.sh").write_text(old + raw + stub + "\nHOME=/x nosuch\n")
        st([x.split(": ")[1] for x in whole()[1]], ["wc-compare", "wc-stub", "home-shim"],
           "--check --all applies every host-dependent rule")
        (root / "tools/a.sh").write_text(old + "sed -i.bak s/a/b/ f\n")
        (root / "tools/gone.sh").write_text("x\n")
        run("git", "add", "tools/gone.sh")
        (root / "tools/gone.sh").unlink()
        st(whole(), (0, []), "--check --all reads the working tree, a deleted file aside, and passes a clean one (null)")
        run("git", "rm", "-q", "--cached", "tools/gone.sh")
        run("git", "commit", "-qam", "clean")
        run("git", "checkout", "-qb", "ok")
        (root / "tools/a.sh").write_text(old + "new <<<x grep -q y\n")
        run("git", "commit", "-qam", "ok")
        res = subprocess.run([sys.executable, "-I", __file__, "--check", "--base", "main"], cwd=d, env=env,
                             capture_output=True, text=True)
        st((res.returncode, res.stdout), (0, ""), "--check on a branch adding no hazard passes (null)")
        st(subprocess.run([sys.executable, "-I", __file__], cwd=d, env=env, capture_output=True).returncode, 2,
           "no arm prints the usage, rc 2")
    # piped: what tests/entities.py reads a workflow step with.
    lost = [("python3 a.py | tee b", "python3"), (".venv/bin/python a.py \\\n  --b | tee c", ".venv/bin/python"),
            ("env X=1 npm test | tee y", "npm"), ("X=1 timeout 9 ./run.sh | tee y", "./run.sh"), ("if gh api x | tee y; then z; fi", "gh"),
            ("gh api x | tee y  # set -o pipefail", "gh"), ("echo 'set -o pipefail'\ngh api x | tee y", "gh"),
            ("D=$(git diff | git hash-object --stdin)", "git"), ('echo "$(git diff | tr a b)"', "git"), ("a b |& tee c", "a"),
            ("python3 - <<'P' | tee y\nx = 1 | 2\nP", "python3"), ("{ a; b; } | tee y", ""), ("(a; b) | tee y", ""),
            ("(set -o pipefail; a)\nb | tee y", "b"), ("set -euo pipefail\nset +o pipefail\nb | tee y", "b")]
    for text, program in lost:
        st(piped(text), [(program, False)], f"piped: {text!r} loses a status")
    for text in ("set -o pipefail\na | tee b", "set -euo pipefail; a | tee b", "if c; then\n  set -eo pipefail\n  (a | tee b)\nfi"):
        st([on for _, on in piped(text)], [True], f"piped: {text!r} keeps it (null)")
    st(piped("a | tee b", True), [("a", True)], "piped: a shell that starts with pipefail keeps it (null)")
    for text in ("a || b", "# a | b", "case $x in a|b) c ;; esac", "case $x in\n  a | b) c ;;\nesac", "a >| b", "a '|' \"|\" b",
                 "cat <<E\na | b\nE"):
        st(piped(text), [], f"piped: {text!r} holds no pipe (null)")
    st([p for p, _ in piped("echo a | python3 b.py | tee c")], ["echo", "python3"], "piped: every program but the last is read")
    for f in fails:
        print("FAIL", f)
    print(f"shell_hazard self-test: {len(seen)} checks, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    if "--check" in sys.argv and "--all" in sys.argv:
        hits = scan_all()
        if hits:
            print("\n".join(hits))
        sys.exit(1 if hits else 0)
    if "--check" in sys.argv:
        base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "origin/main"
        head = sys.argv[sys.argv.index("--head") + 1] if "--head" in sys.argv else "HEAD"
        hits = scan(base, head)
        if hits:
            print("\n".join(hits))
        sys.exit(1 if hits else 0)
    print(__doc__)
    sys.exit(2)
