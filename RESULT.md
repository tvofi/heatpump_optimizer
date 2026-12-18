# R11 carry 41 / I4 enumerator rebuild

main=3f85f410e7b996a15c4fbc37860b9bf950b19f33

VERDICT: RUNNABLE (rebuilt; one reader pair differs from the note, see below)

## Rule (dev/audit/rounds/round11/sweep-I4.md:10-14; also :15-22 for controls)
> `bash dev/audit/rounds/round11/D14/sweep/i4_enum.sh` (39 s) runs every finding's
> seam rule over the whole package (all flow cells, all 4569 leaf strings, all 37
> exception sites, every card STRINGS key, all options fields, every weekday
> reader) and prints one RESULT per reader pair.

The note's path does not exist at main (D14 holds only s1 s2 s3). The script is not recoverable from any ref; `i4_enum.sh` here is a rebuild that runs each finding's own committed probe under dev/audit/rounds/round11 and prints its RESULT lines per reader pair, plus a grep-based weekday-reader scan. Scope limits of the rebuild: D15-s2-01/02/05 need an owner bundle (NOT_RUN); D4-s2-51 has no probe in tree (NOT_RUN); the "4569 leaf strings / 37 sites" counts are whatever each probe measures now (exc_translations reports sites=49, not 37).

## Command
`PYTHONPATH=tests/hastub bash i4_enum.sh` from repo root at main (python3=/opt/hpo/venv-ci/bin/python3)

## Output
```
RESULT D4-s2-01.flow_errors.unfilled_placeholders_total=0 count
RESULT D4-s2-01.flow_errors.missing_error_strings=0 count
RESULT D6-s3-01.prefill.config_pick_missing=0 count
RESULT D6-s3-01.prefill.config_pick_unrenderable_units=0 count
RESULT D6-s3-01.prefill.config_preview_missing=0 count
RESULT D6-s3-01.prefill.config_preview_unrenderable_units=0 count
RESULT D6-s3-01.prefill.config_refusal_missing=0 count
RESULT D6-s3-01.prefill.config_refusal_unrenderable_units=0 count
RESULT D6-s3-01.prefill.options_refusal_missing=0 count
RESULT D6-s3-01.prefill.options_refusal_unrenderable_units=0 count
RESULT D6-s3-01.prefill.config_refusal_changed_vs_preview=0 count
RESULT D10-s2-03.exc_translations.sites=49 count
RESULT D10-s2-03.exc_translations.bad=24 count
RESULT D4-s2-02.services_icons.orphan_icons=0 count
RESULT D4-s2-02.services_icons.exception_strings_missing=0 count
RESULT D4-s2-02.services_icons.exception_placeholders_unsupplied=0 count
RESULT D6-s4-01.card_strings.unresolved_en=0 count
RESULT D6-s4-01.card_strings.unresolved_sv=0 count
RESULT D6-s4-01.card_strings.unresolved_de=0 count
RESULT D6-s4-01.card_strings.unresolved_fi=0 count
RESULT D6-s4-01.card_strings.unresolved_nb=0 count
RESULT D6-s4-01.card_strings.unresolved_da=0 count
RESULT D6-s4-01.card_strings.stale_title_literal_tokens=0 count
RESULT D17-s1-01.options.option_fields_missing=175
RESULT D17-s1-01.options.config_fields_missing=0 []
RESULT D15-s1-02.privacy_gate.synthetic_replay_violations=0 unit=count
RESULT D15-s3-02.rows.samples_without_t=47 unit=count
RESULT D15-s3-02.rows.null_feed_health_on_production_rows=True unit=flag
RESULT D15-s2-05.judges NOT_RUN needs --bundle (owner bundle)
RESULT D15-s2-01.seed_ids NOT_RUN needs --bundle (owner bundle)
RESULT D15-s2-02.seed_age NOT_RUN needs --bundle (owner bundle)
RESULT D4-s2-51.tibber_info NOT_RUN no probe file at this ref
RESULT isoweekday_readers=0
RESULT weekday_readers=10 files
```

## Reading
- Positive control differs from the note: D17-s1-01 option_fields_missing=175 (note: 156), D15-s3-02 samples_without_t=47 / null_feed_health_on_production_rows=True still present. D10-s2-03 exc_translations bad=24 at main (note: 0, "fixed"); the note's 37 sites is now 49. Drift since the note's head, not investigated here.
- Fixed seams reading 0 at main: D4-s2-01 (0), D6-s3-01 (0), D4-s2-02 (0), D6-s4-01 (0), D15-s1-02 (0).

## Null control (perturbation)
`bash i4_enum.sh --perturb` appends one `isoweekday()` read to a temp COPY of grid_fee.py (tree untouched):
isoweekday_readers 0 -> 1.
```
# perturb: appended isoweekday() read to /tmp/tmp.drS0vTtwK3/custom_components/heatpump_optimizer/grid_fee.py (copy)
RESULT isoweekday_readers=1
```
