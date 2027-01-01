## Root cause

**Cause.** The loader keeps a stored rate with 0 samples. The value is the old flat default, clipped since #27 (v3.6.1). In #5033, `382a0517a3` passed the sample count and `84d8744ef7` removed it again, to keep a rate the owner had set. #5067 shares the cause.

**Process state (c).** Tests existed and required the fault: three cases in `tests/guard_pins.py` expected a rate with 0 samples to be kept. The store cannot tell such a rate from an old default.

**Reproduced.** A rate 8 times the default with 0 samples is kept on v12.0.0 and gives way at the fix, with and without the anchor. Control: with 1 or 200 samples both keep it.

**Reach.** Two figures still keep a value with 0 samples at the fix: the hot-water standby rate once its anchors are stored, and the house heat-loss scale. No installation with one is known.

**Cost test** (wall-clock; the chance is an estimate from one escape). Open 5.3 h, one escape in 227 releases: 1.4 min a release. The check costs 0.5 min.

**Countermeasure.** None new. R13-EMITTER-KNOWN plans the rule; its list does not name the house heat-loss scale.

Full analysis: `dev/audit/rca/r13-rca-unsampled-figure.md`.
