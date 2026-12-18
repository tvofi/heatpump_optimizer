#!/usr/bin/env bash
# i4_enum.sh -- rebuilt class-I4 enumerator ("two independent parsers or definitions of
# one concept disagree"), per dev/audit/rounds/round11/sweep-I4.md "## Enumerator":
# runs every finding's seam rule over the whole package and prints one RESULT per reader pair.
# Usage (from repo root, python3 with tests/hastub on PYTHONPATH): bash i4_enum.sh [--perturb]
# --perturb plants one isoweekday() in a COPY of the package; the tree is never edited.
set -u
R=dev/audit/rounds/round11
export PYTHONPATH=tests/hastub
PKG=custom_components
if [ "${1:-}" = "--perturb" ]; then
  T=$(mktemp -d); cp -r custom_components "$T/"; PKG="$T/custom_components"
  echo "# perturb: appended isoweekday() read to $PKG/heatpump_optimizer/grid_fee.py (copy)"
  echo "_planted = __import__('datetime').date.today().isoweekday()" >> "$PKG/heatpump_optimizer/grid_fee.py"
fi
pick() { # label cmd... ; print only RESULT lines, prefixed
  local label=$1; shift
  "$@" 2>&1 | grep -E '^RESULT (unfilled_placeholders_total|missing_error_strings|config_[a-z_]+|options_refusal_[a-z_]+|bad|sites|exception_[a-z_]+|orphan_icons|option_fields_missing|config_fields_missing|unresolved_[a-z]+|stale_title_literal_tokens|synthetic_replay_violations|samples_without_t|null_feed_health_on_production_rows)=' | sed "s/^RESULT /RESULT $label./"
}
pick D4-s2-01.flow_errors       python3 $R/D4/s2/flow_errors.py
pick D6-s3-01.prefill           python3 $R/D6/s3/prefill_placeholders.py
pick D10-s2-03.exc_translations python3 $R/D10/s2/exc_translations.py
pick D4-s2-02.services_icons    python3 $R/D4/s2/services_icons.py
pick D6-s4-01.card_strings      node $R/D6/s4/card_placeholders.mjs
pick D17-s1-01.options          python3 $R/D17/s1/h_enum.py
pick D15-s1-02.privacy_gate     python3 $R/D15/s1/privacy_gate.py
pick D15-s3-02.rows             python3 $R/D15/s3/m7_nullcontrol_rows.py
echo "RESULT D15-s2-05.judges NOT_RUN needs --bundle (owner bundle)"
echo "RESULT D15-s2-01.seed_ids NOT_RUN needs --bundle (owner bundle)"
echo "RESULT D15-s2-02.seed_age NOT_RUN needs --bundle (owner bundle)"
echo "RESULT D4-s2-51.tibber_info NOT_RUN no probe file at this ref"
echo "RESULT isoweekday_readers=$(grep -rn 'isoweekday()' "$PKG" --include=*.py | wc -l)"
echo "RESULT weekday_readers=$(grep -rln '\.weekday()' "$PKG" --include=*.py | wc -l) files"
