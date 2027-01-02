INCOMPLETE
R13-SEAM-HOLD-LEDGER, final review of a7838d05138e012526f7f80f4865cf921c6f77d2 over 8f403f067946. Work in progress; two findings measured, severity of the second not settled.
1. Update from v12.0.0 in the middle of a hold, then a rename before the plan next moves that entity: the mode, the tank and the silent switch stay on the plan's value. 222 entities left in 180 runs, v12.0.0 0 of 180. The migrated hold has no registry id and no value last written.
2. Update, then back to v12.0.0 in the middle of a hold: v12.0.0 cannot read the new record. Mode, tank, silent switch and night registers stay after Off; 0 left where the store is v12.0.0's own.
