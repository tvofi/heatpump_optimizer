INCOMPLETE

AVX-512: yes (`grep -c avx512f /proc/cpuinfo` = 4, one per core; 4 cores).
Note: the box's hook pins OPENBLAS_CORETYPE=Haswell; every run here sets the kernel itself and records what threadpoolctl reports.

## 1. Reproduction (r-*.jsonl; each arm run twice, twins identical)
Red on the head with the SkylakeX kernel only (first step 0.061 kW, idle_coasting, objective 87.048). Green on Haswell, Sandybridge, Prescott (reported as Katmai); Zen resolves to Haswell.
main and the tree before #5026 are green on every kernel here, with identical numbers. NumPy's own AVX-512 dispatch switched off changes nothing.
