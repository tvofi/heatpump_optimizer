VERDICT: PASS

head=4b13bf22f20c69b6a26af769135273dd5ccc2a16
base=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
harness=5d6b454420c2785412b0cde9e5951a745b1918f5
command: SET=again bash d12_no_worse/bits.sh 4b13bf22f20c69b6a26af769135273dd5ccc2a16 88b4b39842505cf7c2b084d1c38ee3a5de9623ee python3
rc=0
seconds=603

Output (d12_no_worse/out-bits/command.log):
    before solved, 296 s
    head solved, 601 s
    again solves 204 204 errors 0 differ 0
    SAME

Result: SAME. Both measured sides solved 204 of 204 with no errors and no differences.
The run used the CI Python (python3 resolves to /opt/hpo/venv-ci, 3.14.7, numpy 2.5.5).
Setup: full history fetched, the three commits verified as commits, detached checkout of the harness commit.
