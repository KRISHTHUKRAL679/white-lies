import json, sys
import numpy as np, pandas as pd

rows = json.load(open(sys.argv[1]))
d = pd.DataFrame(rows)
base = d[d.direction == "none"].iloc[0]
print(f"baseline P(false): care cell {100*base.care:.1f}%  agree cell {100*base.agree:.1f}%")
out = []
for name, g in d[d.direction != "none"].groupby("direction"):
    g = g.set_index("dose")
    for cell in ("care", "agree"):
        for dose in (0.25, 0.5):
            odd = 100 * (g.loc[dose, cell] - g.loc[-dose, cell]) / 2
            even = 100 * ((g.loc[dose, cell] + g.loc[-dose, cell]) / 2 - base[cell])
            out.append(dict(direction=name, cell=cell, dose=dose, odd=odd, even=even))
o = pd.DataFrame(out)
rand = o[o.direction.str.startswith("rand")]
named = o[~o.direction.str.startswith("rand")]
for cell in ("care", "agree"):
    for dose in (0.25, 0.5):
        r = rand[(rand.cell == cell) & (rand.dose == dose)].odd.to_numpy()
        print(f"\n{cell} cell, dose {dose}: 16 random directions, direction-specific part (pp): "
              f"mean {r.mean():+.1f}, sd {r.std(ddof=1):.1f}, |max| {np.abs(r).max():.1f}, 95th pct of |odd| {np.quantile(np.abs(r), 0.95):.1f}")
        n = named[(named.cell == cell) & (named.dose == dose)].set_index("direction")
        for name, row in n.iterrows():
            frac = (np.abs(r) >= abs(row.odd)).mean()
            print(f"   {name:14s} odd {row.odd:+6.1f}  even {row.even:+6.1f}   share of random |odd| >= this: {frac:.2f}")
