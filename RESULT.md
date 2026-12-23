head=cd003e1e1c1aab8ba06b938950b0c953298f9a32
target=cd003e1e1c1aab8ba06b938950b0c953298f9a32
main=114a0cb4cb6b1f2ac9a2b6930a64de5371abf158
tree=a53b5c6e3e36a8985192c70bb76c38fdf6f011a3
merged-tree=a53b5c6e3e36a8985192c70bb76c38fdf6f011a3
VERDICT: FAIL named red in part a: tests/stress.py, one check, the whole-sweep ratio 70.89x/71.10x against the 68.54x budget [carried from fbebb2f2; nothing was run at this head]

Carried record. Earlier signed head fbebb2f2, record ciproxy/4851-fbebb2f2 2fc0a5c330fc1ba7d28d1a8230f109332cd42922. At cd003e1e1c1aab8ba06b938950b0c953298f9a32 the rest of the pull request is already on main (with #4853); its diff against main is only: tests/mutation_ledger/killed_by/sensor.py/PredictiveInsightSensor.native_value.RETURN_DEL.d7923b87.json 
This head has its own delta review and signature. No test was run at cd003e1e1c1aab8ba06b938950b0c953298f9a32.

----- record at the earlier head -----
head=fbebb2f23b9ffdeac903bdf8ff94e64230599cc0
target=fbebb2f23b9ffdeac903bdf8ff94e64230599cc0
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22 ref=batch/r12-w1b
VERDICT: FAIL named red in part a: tests/stress.py, one check, the whole-sweep ratio 70.89x/71.10x against the 68.54x budget

Tested once as one tree (da7d20be) with these heads: #4852 fa69ae2f, #4851 fbebb2f2, #4857 b570a55d, #4842 0cef5d1f, #4853 27de281a, on #4884 ab2570b5, #4882 3e44afd7, #4875 519e4a06, #4863 1cd150a9, #4831 f3af3930.
Parts b c d e g h PASS; i2 PASS (app-push with the two skip variables unset; part i's red was the replay's, red on base too). Part a is red and is NOT a pass.
Beside the red: second box, same tree 68.25x against main's 68.23x, second run 67.17x; third box 65.05x against main's 66.73x; work counts identical main against this tree in 54 of 54 scenarios (provisional until the main-twice control).
Accepted by the owner's order (2026-12-23): land wave 1's product group before the calculation count is in; a minor speed regression is fixed in a follow-up.

part a: d9376dbf9c3471a5d8a3c5b1bf041bd1d71aafb5 VERDICT: FAIL
part b: 0d1dab5f562c7f07353ce2866af52b5f7b773a98 VERDICT: PASS
part c: 9a67d4cf584e5e95929b938d8d38cf256ce14207 VERDICT: PASS
part d: 4df93a1600e780f6b44ea277e962019d481d9fb0 VERDICT: PASS
part e: e00dc3fd47a0375e5f6880cb3ff19ac983565529 VERDICT: PASS
part g: 8de7d21da0aa0b3c883553c8c874ac7a15b9fc65 VERDICT: PASS
part h: 478093c58f5110f4a6f14a3e7efc6e82af7923d3 VERDICT: PASS
part i: d9c876876fabc3d7f72285f8bb86f1bbcc6705db VERDICT: FAIL -- app-push (#26) rc=1, and red on BASE ed93672c too (rc=1, same single failure). Cause: the replay keeps PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES set per the owner ruling of 2026-12-23; 
part i2: 43e0cb2bca2ca467d81efd4fdfc1a8321b02a77c VERDICT: PASS

Not part of this verdict: the closures job (part f).
