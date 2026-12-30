"""guard_pins to its end: a pin function that raises counts as one red instead of stopping the script."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import guard_pins as g
def wrap(n,f):
    def w(*a,**k):
        try: return f(*a,**k)
        except Exception as e: return {f"{n} RAISED {type(e).__name__}: {e}": False}
    return w
for n in [n for n in vars(g) if n.endswith('_pins')]: setattr(g,n,wrap(n,getattr(g,n)))
sys.exit(g.main())
