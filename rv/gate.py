import asyncio, sys, time
sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import solve_gate as g
async def main():
    G=g.SolveGate(plan_s=10.)
    async def cycle(name,secs,interval):
        async with g.what_if_time(G,interval):
            t=g.admit_background(G,name)
            if t is not None: await t.solved(lambda: asyncio.sleep(secs))
        print(name,"ran; slow:",G.slow,"took:",{k:round(v[0],2) for k,v in G.took.items()})
    G.plan_s=.0001
    await cycle("tile",.01,.005); await cycle("rooms",5,.005); await cycle("tile",.01,.005)
    print("tile says:",g.tile_status(G,True,"tile"),"| rooms too slow for a day:",g.too_slow(G,"rooms"))
    await cycle("rooms",.01,.005)
    # a person's ask while the background runs: does it end it?
    G2=g.SolveGate(); G2.plan_s=.0001; began=time.monotonic()
    async def bg():
        async with g.what_if_time(G2,.05):
            t=g.admit_background(G2,"rooms"); await t.solved(lambda: asyncio.sleep(1.))
        print("background ended after",round(time.monotonic()-began,2),"s of its 1 s")
    async def user():
        await asyncio.sleep(.1)
        async with g.user_slot(G2): pass
    await asyncio.gather(bg(),user())
asyncio.run(main())
