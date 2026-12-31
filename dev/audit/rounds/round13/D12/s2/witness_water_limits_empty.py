"""D12.M2/M4 generality witness: directed install `water_limits_empty` (witnesslib.DIRECTED) through setup and one solving cycle.
Run by: python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s2/generality.tsv --repo . --jobs 1"""
import witnesslib
if __name__ == "__main__":
    raise SystemExit(witnesslib.main_directed("water_limits_empty")[0])
