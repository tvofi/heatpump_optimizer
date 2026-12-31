"""The B1 arm of TREE's merge_train.py self-test, cut out verbatim, four times: n1.py TREE. Prints its result per run."""
import pathlib
import sys
import textwrap

seat = pathlib.Path(sys.argv[1]).resolve() / "tools/audit/seat"
sys.path.insert(0, str(seat))
import merge_train as m  # noqa: E402

src = (seat / "merge_train.py").read_text()
i = src.index("    # B1: drive real launch_detached")
arm = textwrap.dedent(src[i:src.index("    tmp.cleanup()", i)])
got = []
ns = dict(vars(m), check=lambda name, ok: got.append("pass" if ok else "FAIL"),
          loop_env_keys=("HPO_LOOP_LEASE", "HPO_LOOP_OWNER", "HPO_LOOP_END_TIME", "HPO_LOOP_EFFECT",
                         "HPO_LOOP_PINNED_HEAD", "HPO_LOOP_HEAD_REF", "HPO_LOOP_LIVE_HEAD", "HPO_STATE_DIR"))
for _ in range(4):
    exec(arm, ns)
print(" ".join(got))
