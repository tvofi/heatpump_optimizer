import sys; sys.path.insert(0,"tools/ci"); import prelude as p
for f in (["custom_components/heatpump_optimizer/const.py","tools/ci/gate.py"],["docs/x.md","tests/entities.py"],["tools/ci/gate.py"],["README.md"],[".github/workflows/governance.yml"],["CLAUDE.md"],["dev/governance/roles/fixer.md"],["dev/audit/harnesses/mutant_guard.py"]):
    print(p.selftests_touched(f), all(x.startswith(p.SELFTEST_PREFIXES) for x in f), f)
