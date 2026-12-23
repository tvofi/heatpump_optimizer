head=3b9ca3e490caf5870f0bac08ef07622ce790f18a
target=3b9ca3e490caf5870f0bac08ef07622ce790f18a
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=c830f7cbb98a6a8c45acbdbe4dd94c551e5b7286
batch=38254fadb1cfc14da9dd3b00fc62ad82db3f94e8 ref=batch/r12-t2
VERDICT: FAIL named red in part de: d is N-swallowed-failure 56 against 54, on main since #4839. e is two of 135 self-test steps (open-pr rc=1 on one check that the merge drivers are installed, beatd rc=143) that failed in the full replay and pass alone, rc=0, on the batch and on the base; why they failed in the replay is not established. The tested batch also held #4848 and #4856, blocked in review since; no other head uses their files

Tested once as one tree with these heads:
#4846 13841ad612e632f8f7647336fb530f23c1778e6d
#4860 3b9ca3e490caf5870f0bac08ef07622ce790f18a
#4844 737178297131261524cbab59dab8ccee152af554
#4839 6ca319baea0f518493b35bff689ccec5170bcead
#4834 03121cd410c675cfe5d991e662025dfac1805269
#4850 4be447b997eb4ed15da2a274957a7c49b31ef61d
#4840 7befffc4e142e6b591edacee09330d0a9929ff1e
#4861 5de35bf7b1e2fcbe3b754b0e953f33e91ae564bb
#4863 1cd150a9b167dc00f9f3209c9f2031834d5a283d
#4864 3a5e8745c3d535aeaa3081517c588b011414fc0e
#4865 4a2a3066092d6e152f2a86c0b1c7a221e96f8667
#4866 ac2eec04b10bfed7b1deb2d5ae143d806c7b79a0
#4868 1b20c91bcd978a9eee929cf208cd6443942482a3
#4869 3622752e77969772d3a72e20a5174f9040053948
#4862 9f36712654179a20f8358f2a483fca6d030d121d
#4780 828f8f76dd1b6c8c884a3d78e31385a67ac60080

part a: 76994bafed739858f2870a5978b7de6c8a877b13 VERDICT: PASS
part b: 9dd9420ee3779269a235b618dea54423843ece60 VERDICT: PASS
part c: a96daca3a30f5f44b94025372a37f22036830c6d VERDICT: PASS
part d: 0a0f4c38298ac8e09a7056987ff2109eddde8f37 VERDICT: FAIL
part e: 28f4ca7b7794fe6d97a66545847c54d5776ee8d3 VERDICT: FAIL (2 steps nonzero in the replay: open-pr rc=1, beatd rc=143; both re-run alone on the batch tree and on BASE with rc=0, see below)

Not part of this verdict: the closures job (part f, ciproxy/batch-r12-t2-38254fad-f).
