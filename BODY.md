Admit Markus8510 to the outside-contributor allowlist (decision 0017), so their fork pull requests are adopted and they can run their own review loops, as for Bankaifan.

Owner order, tvofi 2026-12-03, verbatim: "add Markus8510 in the allow list that enables running their own review loops, like bankaifan".

Second owner order, tvofi 2026-12-03, verbatim: "Actually, add all outside contributors that has created pull requests with real production code so far to that list".

Qualifying set under both orders, from every pull request on the repository (gh api repos/tvofi/heatpump_optimizer/pulls, state all, 2960 PRs, authors counted):
- Bankaifan (id 476059): already listed; 18 PRs, production work includes #3420 and #3529 (custom_components).
- Markus8510 (id 200849483): named by the first order. They authored no pull request (search author:Markus8510 returns 0; they opened issues #4001 and #4002, the COP-source work), so they do not qualify under the second order.
- Every other author is excluded: tvofi, tvofi-seat-author, hpo-author, hpo-approver, github-actions, dependabot and claude[bot] (PRs #616 to #618, an automation app, not a contributor account). No other account authored a PR, so no further entry is added.

The change appends {"login": "Markus8510", "id": 200849483, "type": "User", "since": "2026-12-03", "decision": "0017"} to "contributors" in dev/governance/config/outside_contributors.json. The id was read with gh api users/Markus8510 and matches. The file's comment says only the owner adds an entry; this is the owner's ruling quoted above. Other lists of admitted contributors: none. The Bankaifan and 476059 hits under tools/ and tests/ are self-test fixtures and one email grammar example, not consumers of the allowlist; tools/pr/outside.py reads the file from the base ref. Decision 0017's prose names the first entry only as history and is unchanged.

Needs the owner's approving review (code-owned policy path).

## Head

28fc17901ba1d03887f4ce234f8fc11f563144d5

## Mutation proof

n/a: config-only, no production line

## Null control

The unmodified tree admits only Bankaifan; a Markus8510 fork pull request is not adopted.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
