# `head_ready.py`

- `head_ready.py` — the readiness decision for one pull-request head at one
  stage (`review`, `verdict`, `train`, `merge`), pure: `class_red` classes a
  red context introduced (not red at main's tip, or a PR-only context),
  inherited (red in main's tip's latest completed run) or unread (cancelled
  at the head, or main's reading absent, cancelled or unreadable); `decide`
  walks `TABLE` top-down and answers ready, pending with what it waits on, or
  not ready with one cause (`moved`, `conflict`, `red-introduced`,
  `red-inherited`, `unread`). When: never run directly; ask
  `merge_train.py classify <head> --pr N --stage <stage>`, whose
  `Train.readiness` gathers the facts (`Train.readiness_facts`; main's tip
  read only when the head is red; `orchestrator_tick.py` and `proof_watch.py`
  call it in-process) and appends `stage: <stage> <answer> cause: <cause> reds: <name>=<class>`
  to its usual line, exit codes unchanged in meaning (GREEN 0, RED 1, WAIT 3,
  APPROVAL-OWED 4, REFUSE 2). Row `inherited-named` is the owner's open
  ruling on an inherited red named in the body; it refuses at every stage
  until that ruling is recorded in `dev/programme/RULINGS.md`.
  `--self-test` drives every row at every stage, row R under both values.
