"""The same crashes by season, and by whether it froze afterwards. Run: season.py <wx.json>"""
from turn import *
DAY0 = 181                                                     # 1 July
if __name__ == "__main__":
    for n, v, r, l in (("shut, half the rooms", "shut", 2, 5.), ("equal percentage 25 %, all rooms", "eq 25 %", 4, 2.)):
        for ahead, bias in ((24, 0), (24, 3), (168, 0)):
            ix = ALL[ok(l, ahead, bias)]; res = np.min([many(EM[e], V[v], r, ix) for e in EM], 0); m = ((ix / 24 + DAY0) % 365.25 / 30.4375).astype(int); a = ((ALL / 24 + DAY0) % 365.25 / 30.4375).astype(int); f7 = np.array([X[i:i + 168].min() for i in ix]) < 0
            print(f"{n}, {ahead} h ahead, forecast +{bias} K")
            for t, ms in (("October to April", (9, 10, 11, 0, 1, 2, 3)), ("November to March", (10, 11, 0, 1, 2)), ("May to September", (4, 5, 6, 7, 8))):
                k, w = np.isin(m, ms), np.isin(a, ms).sum(); print(f"  {t:18s} lowered allowed {100 * k.sum() / w:3.0f} %; under 5 C in 3 / 7 / 14 days " + " / ".join(f"{100 * np.mean(x[k] < 5):.0f}" for x in res) + "; under 0 C " + " / ".join(f"{100 * np.mean(x[k] < 0):.0f}" for x in res) + " %")
            if f7.any(): print(f"  frost outdoors within 7 days ({100 * f7.mean():.0f} %): under 5 C within those 7 days {100 * np.mean(res[1][f7] < 5):.0f} %")
