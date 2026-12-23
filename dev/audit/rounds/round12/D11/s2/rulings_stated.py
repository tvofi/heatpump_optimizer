#!/usr/bin/env python3
"""D11.M3 rulings file: entries that a policy file already states (the brief: 'a finding, to drop').

Metric: entries of dev/programme/RULINGS.md (before '## Superseded') paired below with a policy sentence stating the same
obligation, both strings re-read from the tree (whitespace collapsed). A pair whose policy sentence or entry is gone counts 0.
Hooks dev/programme/RULINGS.md's own header rule ('An entry belongs here only while no policy file states it').
Perturbation: --drop KEY removes that entry in memory: the count falls by 1.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/rulings_stated.py [--drop KEY]
"""
import envtail  # thread pin and the contract's tail lines
import argparse, pathlib, re
P = {  # key: (entry text, policy file, policy sentence)
 "raise": ("The raise is ok, but you can rule such cases under your mandate", "CLAUDE.md", "an agent may approve a raise once no payment improving the architecture exists"),
 "denominator": ("I want future rounds to always check everything in their dimension, not only small samples", "dev/governance/roles/COMMON.md", "I want future rounds to always check everything in their dimension, not only small samples"),
 "fold-in": ("outside and owner filed findings and requests should always fold into the ongoing round", "dev/audit/README.md", "an owner-filed or outside-filed item folds into the ongoing round unless its filer explicitly defers it"),
 "freeze": ("prototype local fixes in-round, file proposal permanent fixes", "dev/governance/roles/orchestrator.md", "an instrument fault is worked around by a local prototype"),
 "re-read": ("This file should be excluded by the corpus but still needs to be re-read on changes", "dev/governance/roles/orchestrator.md", "`dev/programme/RULINGS.md` the liveness hook's `policy-corpus.txt` carries as changed"),
 "advisory-fork": ("a security-and-privacy finding the owner decides to fix may go to a draft GitHub security advisory", "CLAUDE.md", "but a draft security advisory and its private fork"),
}
a = argparse.ArgumentParser(); a.add_argument("--drop"); a = a.parse_args(); N = lambda s: re.sub(r"\s+", " ", s)
t = pathlib.Path("dev/programme/RULINGS.md").read_text().split("## Superseded")[0]
E = [N(e) for e in re.split(r"\n(?=- )", t)[1:]]; k = 0
for key, (e, f, s) in P.items():
    ok = key != a.drop and any(e in x for x in E) and s in N(pathlib.Path(f).read_text()); k += ok; print("INFO", key, ok, f)
print(f"RESULT rulings_entries={len(E) - bool(a.drop)} entries\nRESULT entries_policy_states={k} entries")
