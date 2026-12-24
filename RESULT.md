# ciproxy-4880-99608e52: cloud test of #4880's merged head

head=99608e5265daada0d3bc259d998cc4e961e2acd1
target=99608e5265daada0d3bc259d998cc4e961e2acd1
main=f9d635d981b8afb2b3c771f0dd48fb6ca77b8244
tree=c15ccb33d16243157a1d26eb0c613674378b5682

merge origin/main --no-edit: rc=1 (CONFLICT)
conflicting files:
tests/features_actuation.py

The gate was not run: the brief says a conflict is reported and the job stops.
The merge was aborted; the detached head is unchanged.

FAIL: merge of origin/main into 99608e5265daada0d3bc259d998cc4e961e2acd1 conflicts in tests/features_actuation.py; gate not run.

VERDICT: FAIL
