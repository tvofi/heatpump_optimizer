INCOMPLETE

Live review of group R13-BLUEPRINTS, last head read and run ad04bd364d43953faa40f686aff9cca12bf23523 (not frozen yet).

The probes in `probe/` load each blueprint as a real automation in a real Home Assistant core, 2025.6.0 (the oldest the manifest allows) and 2026.12.4. Run one with `HEAD_TREE=<tree> BASE_TREE=<tree of 4989674191b5> PROBE_TMP=<folder> PYTHONPATH=probe python probe/ev.py`; for `econ.py` run `ranks.py` first.

Findings: FOUND.tsv.
