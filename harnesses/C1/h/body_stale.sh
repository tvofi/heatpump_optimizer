#!/bin/bash
# Harness: body_push.sh from a checkout whose HEAD is NOT origin's handoff/t (code not pushed).
# Fixture as body_push.sh's own self-test (stub predictor/lint/packet/landed, real ref_privacy).
# RESULT rc=<n> body_ref=<0|1>  (key: exit status and whether refs/heads/handoff-body/t reached origin)
SH=$(pwd)/tools/audit/seat; W=$(mktemp -d); . tests/throwaway_git.sh
mkdir -p "$W/k/audit/seat" "$W/k/pr" "$W/flags"; cp "$SH/body_push.sh" "$SH/ref_privacy.py" "$W/k/audit/seat/"; cp tools/pr/prepr_receipt.py "$W/k/pr/"
printf '#!/bin/bash\nexit 0\n' > "$W/k/pr/prepr.sh"; printf '#!/bin/bash\nexit 0\n' > "$W/packer"; cp "$W/packer" "$W/landed"; chmod +x "$W/packer" "$W/landed"
throwaway_git_init "$W/o.git" -q --bare; throwaway_git_init "$W/repo" -q; mkdir -p "$W/repo/tools/pr"
printf 'import sys\nsys.exit(0)\n' > "$W/repo/tools/pr/ci_predict.py"
( cd "$W/repo" && throwaway_git_env && echo a > a && git add . && git commit -qm code && git remote add origin "$W/o.git" \
  && git push -q origin HEAD:refs/heads/main && git fetch -q origin && git push -q origin HEAD:refs/heads/handoff/t \
  && echo b > b && git add b && git commit -qm unpushed ) >/dev/null 2>&1
printf '## Head\n\n%s\n\n## Other\n\nthe body\n' "$(git -C "$W/repo" rev-parse HEAD)" > "$W/body.md"
( cd "$W/repo" && throwaway_git_env && W="$W" FLAGS="$W/flags" HPO_HANDOFF_PACKER="$W/packer" HPO_HANDOFF_LANDED="$W/landed" \
  bash "$W/k/audit/seat/body_push.sh" t "$W/body.md" > "$W/out" 2>&1 ); rc=$?
grep "body_push:" "$W/out" | cut -c1-140
echo "RESULT rc=$rc body_ref=$([ -n "$(git -C "$W/o.git" for-each-ref refs/heads/handoff-body/t)" ] && echo 1 || echo 0)"; rm -rf "$W"
