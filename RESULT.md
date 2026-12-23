head=6366e0810626e43a2c7988b92b62f6ebaed06b18
target=6366e0810626e43a2c7988b92b62f6ebaed06b18
main=b91f022aa3237cee4d007076ffbea6ff721c4474
tree=8e0b92d31a752f63bc896939bfdfbe898fc9a253
merged-tree=8e0b92d31a752f63bc896939bfdfbe898fc9a253
VERDICT: FAIL named red carried from the signed head (tests/stress.py whole-sweep ratio; accepted by the owner's order of 18:23Z); nothing was run at this head

Carried record. Signed head 27de281a295b5c6eab9898dc1331e1bb68c5778d, record ciproxy/4853-27de281a-r3h b31d52d8f7fc3473202074474af77c87f62f28d3. 6366e0810626e43a2c7988b92b62f6ebaed06b18 is git's automatic merge of that head with main b91f022a: its tree equals git merge-tree of the two, no conflict.
review_carry asked for a fresh review (tests/golden/claimed_drift.txt); that delta is read by a reviewer and signed at this head. Main now holds wave 1 pull requests this head contained, so its diff against main is smaller than at signing.

----- record at the signed head -----
head=27de281a295b5c6eab9898dc1331e1bb68c5778d
target=27de281a295b5c6eab9898dc1331e1bb68c5778d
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
