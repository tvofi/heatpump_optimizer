head=828f8f76dd1b6c8c884a3d78e31385a67ac60080
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=310bf63fe5257e02a7b3ad4d9ee21d8863615a3a
run.sh rc=0 MODE: SCOPED -- 1 script(s) run, 43 scoped out.
selftests rc=1 ran 24 scripts: policy-lint-mutants owner-only-channel push-script-decisions app-push dependency-graph-census verdict-bus codeql-leg-scope temp-or-machine-path push-names-the-host orchestrator-tick critical-path-and-flow self-tests-outside-seat record-row-generator review-packet roster-library tick-loop throwaway-git-helper merge-train ci-shards ci-probe-instrument ci-predictor prepr beatd selftest-scope; rc=1 for prepr and beatd, rc=0 for the rest
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
--- last 60 lines of 3b/prepr.log (rc=1)
strace: check_seccomp_order_do_child: PTRACE_TRACEME: Operation not permitted
strace: check_seccomp_order_tracer: #0: unexpected exit status 1
strace: seccomp filter is requested but unavailable
strace: test_ptrace_get_syscall_info: PTRACE_TRACEME: Operation not permitted
strace: ptrace(PTRACE_TRACEME, ...): Operation not permitted
--- last 60 lines of 3b/beatd.log (rc=1)
strace: check_seccomp_order_do_child: PTRACE_TRACEME: Operation not permitted
strace: check_seccomp_order_tracer: #0: unexpected exit status 1
strace: seccomp filter is requested but unavailable
strace: test_ptrace_get_syscall_info: PTRACE_TRACEME: Operation not permitted
strace: ptrace(PTRACE_TRACEME, ...): Operation not permitted
TOKENS input_tokens=192 output_tokens=39201 cache_creation_input_tokens=208439 cache_read_input_tokens=7405823 turns=96
METER started=2026-12-23T07:06:27Z finished=2026-12-23T08:09:57Z wall_s=3810 logs_bytes=746046 model=claude-haiku-5-5
