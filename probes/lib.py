"""Shared by the probes: run one version's code from the tree given."""
import os
import sys

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_n] = "1"


def use(tree):
    tree = os.path.abspath(tree)
    sys.path[:0] = [os.path.join(tree, x) for x in ("tests", "tests/hastub", "custom_components")]
    import heatpump_optimizer
    assert heatpump_optimizer.__file__.startswith(tree), heatpump_optimizer.__file__
    return os.path.basename(tree)
