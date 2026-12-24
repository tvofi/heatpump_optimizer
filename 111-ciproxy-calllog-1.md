Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

THE SCRIPT EXISTS (binding; overrides "write ONE script", the order of the commands and the shape of the record in this brief): `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:whole.py > $HOME/whole.py`. It does the checkout and the merge, checks and repairs the box (every pinned module, the coverage job's tracer, node, strace), runs the plan in a fixed order with the short required steps first, publishes RESULT.md and the logs to your result ref as it goes and from a trap, and writes the one VERDICT line. Do not write a script of your own and do not change this one.
1. Write $HOME/plan.txt, outside the checkout: every command this brief names, one a line, none left out; `<name> :: <command>` names a line. `@wave` stands for all steps of governance.yml's wave-script job with the fold_ledger check, `@coverage` for the coverage job's measuring step, `@selftests` for the instrument self-tests the diff selects (do not list them yourself). Name the closures lines `derive_closures :: ...` and `closure-check :: ...`, the second reading the folder the first wrote under $RUNNER_TEMP. For "<main>" write $PINNED. A WHOLE test also holds `@wave` and `@selftests`. A plan that lacks a step every whole test owes ends in PART-PASS and names it; that is no pass.
2. `python3 $HOME/whole.py order $HOME/plan.txt` prints the order: read that nothing is missing.
3. Start it once, in the background, from the repository: `python3 $HOME/whole.py run --ref ciproxy/<your result ref> --head <the full sha> --from <the branch the brief names, or refs/pull/<n>/head> --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole`. Add --no-merge only when the brief says to test the head without main. Then wait as CLAIM.md says (wait_for.sh on $HOME/done-whole) until DONE. Never set FRUGAL_ALLOW_INLINE.
4. A `BOX: missing <name>` line means this machine lacked a program or a module: that is never a FAIL of the pull request, and the record says INCOMPLETE. Do not edit the record. If a step cannot be said in a plan line, say so in your DONE line.
A test script run outside tests/run.sh needs PYTHONPATH=tests/hastub and nothing more; whole.py sets it. homeassistant is never installed.

# ciproxy-calllog-1: whole.py on main at 6f2a57ea, with every GitHub call of the tests written down (blocks nothing)

tvofi/heatpump_optimizer. Read-only: no pull request, no push except the result ref and the call list below. A red step is reported, never repaired. The question is only which test script calls GitHub, and how often.
Head: 6f2a57ea021bb4e11cbdec687351f96efcf7078d, on `main`. Pass --no-merge.

FIRST, in the same shell that later starts whole.py:
1. Write the script at the end of this brief to $HOME/calllog_install.sh, unchanged. Run `bash $HOME/calllog_install.sh $HOME/calllog`, then the `export PATH=...` line it prints. `command -v gh curl` must now name $HOME/calllog/bin.
2. Check it: `gh api repos/tvofi/heatpump_optimizer/git/ref/heads/main >/dev/null; python3 -I -c "import urllib.request; urllib.request.urlopen('https://api.github.com/repos/tvofi/heatpump_optimizer/git/ref/heads/main').read()"; cat $HOME/calllog/calls.log` must show one gh line and one python line. If one is missing, say so in the DONE line and go on.
3. In the background, until whole.py is done: every 3 minutes push $HOME/calllog/calls.log as the only file of a parentless commit to refs/heads/ciproxy/calllog-1-calls (force on that one ref only). It holds script names and paths of GitHub, no header and no query; look at it once before the first push, and push nothing if it holds a token or an address.

Then write exactly these lines to $HOME/plan.txt:

```
@wave
node tools/policy/policy_lint.mjs
entities :: python3 tests/entities.py
prepr :: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh
prepr-selftest :: bash tools/pr/prepr.sh --self-test
run.sh :: GATE_SCOPE=full GOLDEN_REF=HEAD^1 GOLDEN_MODE=drift ./tests/run.sh
derive_closures :: echo tests/entities.py > "$RUNNER_TEMP/one.txt" && GOLDEN_REF=HEAD^1 ./tests/derive_closures.sh --scripts-from "$RUNNER_TEMP/one.txt" --out-dir "$RUNNER_TEMP/closures" --record-only
closure-check :: python3 -u tests/closure.py check --in-dir "$RUNNER_TEMP/closures" --partial
@coverage
mutation :: python3 tests/mutation_table.py --base HEAD^1 --max 0
@selftests
```

From the repository: `python3 $HOME/whole.py run --ref ciproxy/calllog-1 --head 6f2a57ea021bb4e11cbdec687351f96efcf7078d --from main --no-merge --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole` in the background, and wait as CLAIM.md says. At the end push calls.log once more. In the DONE line: the ten most frequent `script | path` pairs of calls.log with their counts.

```
#!/bin/bash
# calllog_install.sh <dir>: every gh and curl call and every Python web request is written down with the script that made it, then goes on as usual.
D=$1; mkdir -p "$D/bin"; : > "$D/calls.log"
for t in gh curl; do r=$(command -v $t) || continue; cat > "$D/bin/$t" <<X
#!/bin/bash
p=\$PPID; w=; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do c=\$(ps -ww -o args= -p "\$p" 2>/dev/null); m=\$(grep -oE '(tests|tools|\.claude/workflows)/[A-Za-z0-9_/.-]+\.(py|sh|mjs)( --[a-z-]+)?' <<<"\$c" | head -1); [ -n "\$m" ] && w="\$w<\$m"; p=\$(ps -o ppid= -p "\$p" 2>/dev/null | tr -d ' '); [ "\${p:-1}" -gt 1 ] || break; done
a=; for x in "\$@"; do case \$x in api|pr|run|issue|search|list|view|checks|graphql|--paginate|--watch) a="\$a \$x";; https://*|http://*|repos/*|/repos/*) x=\${x%%\\?*}; case \$x in *@*) x=CUT;; esac; a="\$a \${x:0:140}";; esac; done
echo "\$(date -u +%T) $t \${w:-<session} | \$a" >> "$D/calls.log"
exec $r "\$@"
X
chmod +x "$D/bin/$t"; done
cat > "$D/calllog_site.py" <<X
import sys, time, os
try:
    import http.client as h
    _r = h.HTTPConnection.request
    def request(self, method, url, *a, **k):
        if "127.0.0.1" not in str(self.host) and "localhost" not in str(self.host):
            try: open("$D/calls.log", "a").write("%s python <%s | %s %s%s\n" % (time.strftime("%T", time.gmtime()), " ".join(sys.argv[:2])[-90:], method, self.host, str(url).split("?")[0][:140]))
            except OSError: pass
        return _r(self, method, url, *a, **k)
    h.HTTPConnection.request = request
except Exception: pass
X
for py in $(command -v python3) $(ls /opt/hpo/venv-ci/bin/python3 ~/.local/state/hpo/venv-ci/bin/python3 2>/dev/null); do s=$("$py" -c 'import site; print(site.getsitepackages()[0])') && cp "$D/calllog_site.py" "$s/calllog_site.py" && echo "import calllog_site" > "$s/calllog_site.pth"; done
echo "export PATH=$D/bin:\$PATH"
```


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-calllog-1`