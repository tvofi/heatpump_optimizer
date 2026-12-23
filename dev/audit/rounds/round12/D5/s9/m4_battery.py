#!/usr/bin/env python3
"""D5-s9 M4 mechanical battery: criteria C2 (resolvable names) and C5 (sentence length).

Metric: per file, C2 = units naming a path or code identifier that no tracked file (path) or no
code token or string (identifier) of the baseline holds; C5 = units with a sentence over 40 words.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_battery.py --repo <a clone holding the baseline> [--ref X] [--tsv OUT]
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64, 4 CPUs. Expected: see REPORT.md; exact.
Key of the count: the unit text the ledger parses from the tree and the names the tree defines.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import argparse, builtins, io, keyword, re, subprocess, sys, time, tokenize
sys.path.insert(0, "tools/audit")
import text_ledger as T

FILES = ["tests/entities.py", "tests/nightly_ha.py", "tests/plant_cells.py", "tests/plants.py"]
SPLIT = re.compile(r"(?<=[.!?:;])[)\"'`]*\s+|\n\s*\n|\n#?\s*(?=[-*] |\d+[.)] )")
PATH = re.compile(r"(?<![\w/])((?:[\w.-]+/)+[\w.-]+\.(?:py|js|mjs|sh|md|mdc|json|yml|yaml|txt|toml)|[\w-]+\.(?:py|js|mjs|sh|yml|yaml))(?![\w])")
IDENT = re.compile(r"(?<![\w/.-])(_?[a-z][a-z0-9]*(?:_[a-z0-9]+)+|_?[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+|[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+|[a-z]+(?:[A-Z][a-z0-9]+)+)(?![\w-])")

# Adjudicated by reading each flagged unit: a name of another project (Home Assistant, HACS, hassfest,
# CPython, Linux, node), a placeholder or scratch-tree file the check itself writes, a name quoted as
# history (a renamed id, a retired literal), or a symbol of a tracked audit harness the unit names.
OTHER = set("""_async_add_hass_job CAP_SYS_PTRACE ptrace_scope ERR_MODULE_NOT_FOUND system_log
async_get_info_file_contents markdownWithRepositoryContext showGitHubWeb no_score _async_configure MAX_ARG_STRLEN
renderShowFormStepFieldLabel hot_water_energy hot_water_cost mixed_hot_water _sentence_case name_order_intruders
family_splits_by_entity_id split_blocks_entity_id split_interlopers_entity_id families_split_entity_id family_metrics
families_split_name_sv sv_only_divergent_families family_lcp_divergence_sv PREFIX_FAMILIES
CUSTOM_INTEGRATION_SERVICE_SCHEMA SEAT_AUTHOR_TOKEN entity_base_classes_outside_entity_py ATTR_STATE_CLASS ATTR_OPTIONS
STATE_UNKNOWN RE_TRANSLATION_KEY ensure_not_same_as_default CUSTOM_INTEGRATION_EXTRA_SCHEMA_DICT field_name fork_exec
POSIX_SPAWN_CLOSEFROM CONF_X migrate_deprecated_entity_members protect_loop loop_thread_id block_async_io
integration_frame _PREVIOUSLY_REPORTED format_stack ignore_cleanup_errors""".split())
OTHER_PATH = re.compile(r"^(file|other|X|x|a|b|gone|p\d+|pv|door|bimp|bfrom|bbytes|rebound|derived|prose|warn|report|handler)\.py$"
                        r"|^tests/(other|a|b|x|p\d+|pv)\.py$|^docs/arch\.md$|^(climate|sensor)/(const|__init__)\.py$"
                        r"|^icons\.py$|^script/hassfest/|^helpers/|^min\.js$|^tools/audit/README\.md$|^configuration\.yaml$"
                        r"|^tools/gen_device_fixtures\.py$|^tests/mutation_ledger/killed_by/sensor\.py$|^\./\.github/")


def gone(c2):
    """The flags left after OTHER: names the unit presents as this repository's own, which it does not hold."""
    return [c for c in c2 if not (c[5:] in OTHER if c.startswith("name:") else OTHER_PATH.match(c[5:]))]


def plain(t):
    return "\n".join(re.sub(r"^\s*#+ ?", "", l) for l in t.splitlines())


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, errors="replace").stdout


def tree(repo, ref):
    """(tracked paths, basenames, every word of code and strings; Python comments removed)."""
    paths = git(repo, "ls-tree", "-r", "--name-only", ref).split("\n")
    if len(paths) < 100:
        sys.exit("--repo must name a clone that holds --ref: the tracked paths are read from it")
    words = set(dir(builtins)) | set(keyword.kwlist)
    for p in paths:
        if not re.search(r"\.(py|js|mjs|sh|json|ya?ml|toml|txt|html)$", p) or p.startswith("dev/audit/rounds/"):
            continue
        s = T.read(".", p) or git(repo, "show", f"{ref}:{p}")
        if p.endswith(".py"):
            try:
                toks = tokenize.generate_tokens(io.StringIO(s).readline)
                docs = {(l, x) for l, k, x in T.py_units(s, "D5") if k == "docstring"}
                dl = {l for l, _ in docs}
                s = " ".join(t.string for t in toks if t.type != tokenize.COMMENT
                             and not (t.type == tokenize.STRING and t.start[0] in dl))
            except (SyntaxError, tokenize.TokenError):
                pass
        words |= set(re.findall(r"\w+", s))
    return set(paths), {p.rsplit("/", 1)[-1] for p in paths}, words


def flags(text, paths, bases, words):
    t = plain(text)
    c2 = []
    for m in PATH.finditer(t):
        p = m.group(1).removeprefix("./")
        if p not in paths and not any(q.endswith("/" + p) for q in paths) and p not in bases:
            c2.append("path:" + m.group(1))
    c2 += ["name:" + n for n in dict.fromkeys(IDENT.findall(t)) if n not in words]
    longest = max((len([w for w in s.split() if re.search(r"\w", w)]) for s in SPLIT.split(t)), default=0)
    return c2, longest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default="3b7bae2f984dbdc4b29666e326816db30af4c2ce")
    ap.add_argument("--tsv")
    a = ap.parse_args()
    env = tree(a.repo, a.ref)
    rows, w0, c0 = [], time.thread_time(), time.process_time()
    for f in FILES:
        us = T.units_of(f, T.read(".", f), "D5")
        r = [(u, *flags(u[3], *env)) for u in us]
        rows += r
        print(f"RESULT units[{f}]={len(us)} units")
        print(f"RESULT c2_flagged[{f}]={sum(bool(x[1]) for x in r)} units")
        bad = [(x[0], gone(x[1])) for x in r if gone(x[1])]
        print(f"RESULT c2_gone[{f}]={len(bad)} units")
        for u, g in bad:
            print(f"   gone line {u[1]} {u[0]} {' '.join(g)}")
        print(f"RESULT c5_over40[{f}]={sum(x[2] > 40 for x in r)} units")
    if a.tsv:
        with open(a.tsv, "w") as h:
            for u, c2, n in rows:
                h.write(f"{u[0]}\t{u[1]}\t{n}\t{','.join(c2)}\n")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-w0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as h:
        print(f"RESULT swapins={sum(int(l.split()[1]) for l in h if l.startswith('pswpin'))} count (since boot)")


if __name__ == "__main__":
    main()
