INCOMPLETE
# fix-r13-settings-table: state
Code: refs/heads/handoff-wip/r13-settings-table-wip. Base: origin/main 4989674191 + refs/heads/handoff-wip/r13-assistant-removal-wip 8e596873b1.
## Done
- read: brief, ADR-R13-009, 16 issues, 14 carries, form, services, quick setup
## Design
- `setting_ranges.py` (imports only const): the option rows as data (page, key, default, field kind with range/step/unit, shown-if name, group). config_flow renders it.
- `setting_rules.py`: one judge over the configuration a save would leave; only the pair a save touches.
## Next
- golden of the rows before the move, then the move, then rules, services, texts, learner, notices
