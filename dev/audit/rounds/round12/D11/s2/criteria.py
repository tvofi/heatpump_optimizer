#!/usr/bin/env python3
"""Enumerator of the D11 step-2 standards universe owned by sub-seat `standards` (all but OpenSSF Scorecard).

Command: python3 dev/audit/rounds/round12/D11/s2/criteria.py [--group G]
Prints one criterion per line as `<group>\t<id>`; RESULT criteria=<n>.
Sources, fetched 2026-12-19: https://slsa.dev/spec/v1.2/build-requirements (requirement table);
https://www.bestpractices.dev/en/criteria/0 (Change Control, Reporting, Quality: Automated test suite and
New functionality testing); https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf (GOVERN subcategories,
NIST AI 600-1 GV actions folded per subcategory); ISO/IEC 42001:2023 clause 10 (paywalled; the harmonized
structure's clause 10 items); https://genai.owasp.org/llm-top-10/ (2025: LLM01, LLM05, LLM06).
"""
import sys
U = {
 "SLSA": ["producer.choose-platform", "producer.consistent-build", "producer.distribute-provenance",
          "platform.provenance-exists(L1)", "platform.provenance-authentic(L2)", "platform.provenance-unforgeable(L3)",
          "platform.hosted(L2)", "platform.isolated(L3)"],
 "BADGE": ["repo_public", "repo_track", "repo_interim", "repo_distributed", "version_unique", "version_semver",
           "version_tags", "release_notes", "release_notes_vulns", "report_process", "report_tracker",
           "report_responses", "enhancement_responses", "report_archive", "vulnerability_report_process",
           "vulnerability_report_private", "vulnerability_report_response", "test", "test_invocation", "test_most",
           "test_continuous_integration", "test_policy", "tests_are_added", "tests_documented_added"],
 "NIST": [f"GOVERN {c}" for c in ("1.1 1.2 1.3 1.4 1.5 1.6 1.7 2.1 2.2 2.3 3.1 3.2 4.1 4.2 4.3 5.1 5.2 6.1 6.2".split())],
 "ISO42001": ["10.1 continual-improvement", "10.2a1 control-and-correct", "10.2a2 deal-with-consequences",
              "10.2b1 review-nonconformity", "10.2b2 determine-causes", "10.2b3 similar-exist-or-could-occur",
              "10.2c implement-action", "10.2d review-effectiveness", "10.2e change-management-system",
              "10.2 documented-information"],
 "OWASP": ["LLM01:2025 prompt-injection", "LLM05:2025 improper-output-handling", "LLM06:2025 excessive-agency"],
}
g = sys.argv[sys.argv.index("--group") + 1] if "--group" in sys.argv else None
n = 0
for k, v in U.items():
    if g and k != g:
        continue
    for c in v:
        print(f"{k}\t{c}"); n += 1
print(f"RESULT criteria={n}")
