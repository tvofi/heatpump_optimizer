head=fc812189c61a66298ac9ed00e07f6d695a4d1907
target=fc812189c61a66298ac9ed00e07f6d695a4d1907
merged-tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
batch=988c80f81bb79dd1df5284aba8596b125f4f68d1 ref=batch/r12-w2c
VERDICT: FAIL named red in the batch, parts a and e (see below); judge before landing

Batch 988c80f8 (on batch/r12-w2b), which contains this head.
Named red, part a: the first tests/stress.py run missed one per-scenario CPU budget (shoulder/tariff+pv+cycle 410x against 387x; same-host sweep 1.019x). The re-run alone under the gate lock is rc 0, 136 of 136, same-host sweep CPU 0.939x. The plain-BASE run gives no comparison (it compares the tree with itself).
Part e (parts e and i, e: ec4e6c27), VERDICT FAIL: verdict-bus, review-packet, ci-predictor and prepr are red on the batch. On plain base a19c1343 verdict-bus and review-packet are green (so red from a batch member; only #4830 touches review_packet.py), ci-predictor and prepr are red on base too. A head that does not touch review_packet.py, such as #4881 (files: D15.md, its delivery row, tests/replay.py, tools/replay/debug_replay.py), owns neither of the two batch-only reds.

part a: 02182bd12dae860e8a6d6b3f6a6c9c937b394a4e VERDICT: FAIL
part b: 7c480f1d6dfc47c65012b2262b73a0511f9d5c4a VERDICT: PASS
part c: fdbdc99207ff509f5cf3d21edfaaafb250bc7afd VERDICT: PASS
part d: 514bbe7c2972d726411009f5e8b0c92eeed1c54b VERDICT: PASS
part e: c4773724994297eca89c5949f24132db8cf1981d VERDICT: FAIL
part f: d6497e09d403ba3a1e7b35cbd3d5a841abedf0ab VERDICT: PASS
part g: b71587886c9ca1da48d00f9c232f72604bb1adb3 VERDICT: PASS
part h: cc61e6eb981c944b7bd0bbd2c8aacb75ab8b6c6a VERDICT: PASS

