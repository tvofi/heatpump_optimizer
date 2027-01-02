INCOMPLETE
Review of R13-BACKUP-HEATER at de4f179cacce944d0b9befce6761129cb510ec2e against 27852e18712c. Points that stand so far; still running: on-change flags, pictures, words.
1. BLOCK contract: a house that named no heater is told one ran. Compressor 72 h over its configured nameplate, no heater field set: saving 165.60 -> 38.00 and a card block "Electric heater 72.0 h, in mild weather, check heating curve".
2. BLOCK contract: answering "no" to "Is an electric heater without a signal of its own on this meter?" drops the cost of a heater that HAS a signal and is on the meter: receipt line 39.05 -> none.
3. BLOCK contract: the cost shown is the draw over 1.15 x nameplate, not the heater's: 39.05 shown, 216 used.
4. BLOCK harness: three "surface" checks stand after sys.exit in tests/features_surface.py and never run.
