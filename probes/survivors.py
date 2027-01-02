"""The mutants the group's own section lets through, against every section of the test scripts that could hold them.

usage: survivors.py <tree to change in place>
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tree = sys.argv[1]
text = open(os.path.join(HERE, "mutants.py")).read().split("\ndef run(")[0]
sys.argv = ["mutants.py", tree]
space = {"__file__": os.path.join(HERE, "mutants.py")}
exec(compile(text, "mutants", "exec"), space)


def titles(script, words):
    """The sections of ``script`` whose text holds one of ``words``."""
    lines = open(os.path.join(tree, "tests", script + ".py")).read().splitlines()
    starts = [(i, m.group(1)) for i, line in enumerate(lines) if (m := re.match(r"R\.section\(\s*[\"'](.*)[\"']\s*\)?", line))]
    for (i, title), (j, _) in zip(starts, starts[1:] + [(len(lines), "")]):
        if any(re.search(w, "\n".join(lines[i:j])) for w in words):
            yield title


WHERE = {
    "end read off the shipped levels": [("features_plan", [r"Approach\(np", r"approach="])],
    "reference day without the hour": [("features", [r"reference_day\b", r"schedule_days\b"]), ("features_plan", [r"reference_day\b", r"schedule_days\b"])],
    "what-if's reference without the hour": [("features_plan", [r"reference_cost\b", r"_price_reference\b"]), ("features", [r"reference_cost\b", r"_price_reference\b"])],
    "ends dropped where peaks tie": [("features_plan", [r"_committed_ends\b", r"peak_distinct_days"])],
    "as many days as peaks count as a tie": [("features_plan", [r"_committed_ends\b", r"peak_distinct_days", r"_descent_pair\b"])],
}
for name, scripts in WHERE.items():
    path, old, new, times, _ = space["MUTANTS"][name]
    full = os.path.join(tree, path)
    kept = open(full).read()
    out, n = (old.subn(new, kept) if isinstance(old, re.Pattern) else (kept.replace(old, new), kept.count(old)))
    assert n == times, (name, n)
    for script, words in scripts:
        for title in titles(script, words):
            for state, body in (("mutant", out), ("as is", kept)):
                open(full, "w").write(body)
                try:
                    done = subprocess.run([sys.executable, os.path.join(HERE, "section.py"), tree, script, title[:60]], capture_output=True, text=True, timeout=200)
                    said = done.stdout + done.stderr
                except subprocess.TimeoutExpired:
                    said = "SECTION: timeout"
                finally:
                    open(full, "w").write(kept)
                line = next((x for x in said.splitlines() if x.startswith("SECTION")), "raised: " + (said.strip().splitlines() or [""])[-1][:140])
                bad = [x.strip()[:170] for x in said.splitlines() if x.strip().startswith("FAIL")]
                print(f"{name} | {script} {title[:60]} | {state} | {line.split(':', 1)[-1].strip()[:110]} {bad}", flush=True)
                if state == "mutant" and not bad and "raised" not in line:
                    break  # it passes: nothing to compare
