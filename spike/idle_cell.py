"""One house of the finder's idle_charge.py (D12-s3). Args: cell index 0-4, or null | wood."""
import sys; sys.path[:0]=["dev/audit/rounds/round13/D12/s3"]
import idle_charge as I
C=set(range(3,49,9)); cells=[{}, {"outdoor":8.0}, {"outdoor":18.0}, {"tank":300.0}, {"outdoor":-12.0}]
a=sys.argv[1]
r=I.day(C,duty=True) if a=="null" else I.day(C,**cells[int(a)])
print(f"IDLE {a} idle_booked_space={sum(x[2] for x in r if x[1]=='idle'):.3f} other_booked_space={sum(x[2] for x in r if x[1]!='idle'):.3f} booked_hot_water={sum(x[3] for x in r):.3f} kWh")
