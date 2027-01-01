INCOMPLETE
R13-SEAM-NOTICES, live review of the repair notices; head read: 8199faf10d83f7557fda385813f6c4a4f48c933b, base 33fe6194ce6a.
Findings are in FOUND.tsv, each with its probe under probes/. A probe runs from the root of a checkout:
PYTHONPATH=tests:tests/hastub python3 probes/<probe>.py (the registry in probes/reg.py keeps ignored flags and restarts as Home Assistant does).
