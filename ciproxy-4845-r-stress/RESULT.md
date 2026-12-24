# ciproxy-4845-0437a8e4-r-stress

head=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
target=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
main=744e9a7735ba788ef6ce750e2d32f242361a0a5b
tree=961ba25741f709f85bab6080acb6f361b33f1593

Planned commands, each with its rc or NOT RUN:
checkout rc=0
install-merge-driver rc=0
merge-main rc=0
setup-pip rc=0
stress rc=0

Setup note: setup-pip is the hash-pinned install of tests/requirements-ci.txt, as ci.yml sets up the test lane. It is not a verdict step; its rc is recorded above.

VERDICT: PART-PASS stress
