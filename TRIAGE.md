# Triage: outside comment on pull request 4013, and the re-listed issue #4167

Seat `outside-0105`, measured at `origin/main` 578ebe43c3; live roster read at `origin/handoff/audit-r11-roster`
5eab28ab79. Nothing was posted to either thread.

## #4167: the same item, no new triage

The issue has no comments. Its one event after the first triage (`handoff-body/outside-4167-triage` b0f707b181,
2026-12-06T22:34Z) is the reporter's body edit of 23:00:08Z, which only reformats "Your setup" as a list and adds two
manual links; the request is word for word the same. The board still lists it because `R11-OUTSIDE-THERMAL-PRICE` is on
neither the roster at 5eab28ab79 nor the drain queue: the ROSTER-OPS of that ref were never enqueued. They stand as
written. The `set-after R11-DOCS-SCREENSHOTS` line was re-read at 5eab28ab79: the group's edges are the eighteen the
line lists, so it is current. After the group lands: `outside_intake.py answer --issue 4167`.

## #4013: owed=answer, with one carry to the live part 2

Comment 7467101917 (rasenschachmatt, 2026-12-06T23:32Z, with a screenshot this seat did not open): with a performance
map entered, COP learning is still shown, which the reporter reads as contradicting an interpolated COP.

- **By design, and documented.** `docs/configuration.md`, "Performance map": the learned correction still multiplies
  the map, and saving a map restarts it with no samples.
- **The remedy is already owed.** `R11-OUTSIDE-COP-SOURCE-P2` (not-started, design approved) carries the requirement
  from issue 4002 for a switch that turns learning off under a map. No new group and no new design: this is the same
  requirement seen from the card.
- **One measured gap goes with it.** `ModelStatusSensor` publishes `cop.basis` under a map; the card's `copState` and
  its `health.learn_cop` row never read it, so the card does not say a map is in force. Carried to the same group
  (`CARRY-P2.txt`), with the card and its test added to the group's files.
- Not refused, not deferred: it folds into the round through the live group.

## ROSTER-OPS

```
git fetch origin handoff-body/outside-4013-triage && git show FETCH_HEAD:CARRY-P2.txt > "$HPO_STATE_DIR/outside-4013-carry-p2.txt"
python3 tools/audit/seat/roster_queue.py enqueue 'append-carry R11-OUTSIDE-COP-SOURCE-P2 @'"$HPO_STATE_DIR"'/outside-4013-carry-p2.txt' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-files R11-OUTSIDE-COP-SOURCE-P2 --add custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js --add tests/card.mjs' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
```

Both ops ran clean as functions on a copy of the roster at 5eab28ab79, not through the queue.

## Reply

`REPLY-4013.md` on this ref, for `tools/pr/gh_comment.py` on pull request 4013. It links the plan page.

## Carry

- Carry: the card files join `R11-OUTSIDE-COP-SOURCE-P2`, which then shares the card with `R11-OWNER-LANGUAGES` and the
  live card groups; no after-edge is added, the hot file orders them at merge.
