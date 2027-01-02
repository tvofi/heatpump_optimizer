"""stop_hook.py with a radio that has 1, 2 or 4 orders under way at once, and today's stop (no valves) beside it. Counts over 4 to 12 valves, 0.2 to 2 s an order, none to two valves that do not answer (5 or 10 s each)."""
import asyncio, logging, os, sys
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub"), os.path.dirname(os.path.abspath(__file__))]
import stop_hook as s, stop_serial

if __name__=="__main__":
    logging.disable(logging.CRITICAL); real = asyncio.Lock
    print(f"{'under way at once':>18s}{'hook':>6s}{'shape':>20s}{'stops':>7s}{'pump back within 10 s':>23s}{'latest':>8s}{'valves told, %':>16s}")
    for width in (1, 2, 4):
        asyncio.Lock = lambda w=width: asyncio.Semaphore(w)                              # the radio of stop_hook.once
        for hook in (False, True):
            for shape in ("today", "beside", "after"):
                back, late, told, tot, n_ = 0, 0., 0, 0, 0
                for n in (4, 6, 8, 12):
                    for air in (.2, 1., 2.):
                        for asleep, dead in ((0, 0.), (1, 5.), (1, 10.), (2, 5.)):
                            loop = stop_serial.Loop(); k = 0 if shape=="today" else n
                            got, hp = loop.run_until_complete(s.once("beside" if shape=="today" else shape, k, air, dead, 0 if shape=="today" else asleep, hook))
                            for t in asyncio.all_tasks(loop): t.cancel()
                            loop.run_until_complete(asyncio.sleep(0)); loop.close(); n_ += 1
                            back += hp!="never"; late = max(late, 0. if hp=="never" else float(hp[:-2])); told += got; tot += k
                print(f"{width:18d}{'yes' if hook else 'no':>6s}{dict(today='today, no valves', beside='beside (the note)', after='after the pump')[shape]:>20s}{n_:7d}{back:23d}{late:7.1f}s{(f'{100 * told / tot:.0f}' if tot else '-'):>16s}")
