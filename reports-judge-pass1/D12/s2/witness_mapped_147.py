"""D12.M2/M4 generality witness: one install (seed 147, every sensor mapped) through setup and one solving cycle; see witnesslib.py.
Run by: python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s2/generality.tsv --repo . --jobs 1"""
import witnesslib
if __name__ == "__main__":
    raise SystemExit(witnesslib.main(147, True)[0])
