"""Reproduce Figure 1 from derived window-error rows, without original coordinates."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
root = Path(__file__).resolve().parents[1]
rows = []
for c in range(1, 5):
    df = pd.read_csv(root / "results" / f"util_const{c}_real_raw.csv")
    robust = df[df["method"] == "all_robust"].copy()
    assert not robust.duplicated(["file", "window"]).any(), "One robust estimate per window required."
    for mode in (2, 3):
        rows.append({"constellation": c, "tdoa": mode, "windows": int((robust["tdoa"] == mode).sum())})
coverage = pd.DataFrame(rows)
assert coverage["windows"].sum() == 4599
assert coverage.groupby("tdoa")["windows"].sum().to_dict() == {2:2918,3:1681}
coverage.to_csv(root/"results"/"util_window_coverage.csv",index=False)
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42,
                     "ps.fonttype":42,"axes.spines.top":False,"axes.spines.right":False})
fig, ax = plt.subplots(figsize=(5.9,3.4),layout="constrained")
x=np.arange(4)
for mode,shift,color,pattern in [(2,-.19,"#1769a0",""),(3,.19,"#efb342","///")]:
    n=coverage[coverage.tdoa.eq(mode)].windows.to_numpy()
    bars=ax.bar(x+shift,n,.36,label=f"TDoA{mode}",color=color,edgecolor="#263747",linewidth=.7,hatch=pattern)
    ax.bar_label(bars,fmt="%d",padding=3,fontsize=9)
ax.set_xticks(x,["C1","C2","C3","C4"])
ax.set_xlabel("Anchor constellation")
ax.set_ylabel("Evaluated windows")
ax.set_ylim(0,1400)
ax.set_yticks(np.arange(0,1401,200))
ax.yaxis.grid(True,color="#d9d9d9",linewidth=.55)
ax.set_axisbelow(True)
ax.legend(loc="upper right",frameon=False,ncol=2)
out=root/"figures"/"util_window_coverage"
for suffix in (".png",".pdf",".eps"):
    fig.savefig(out.with_suffix(suffix),dpi=600)
plt.close(fig)
print(coverage.to_string(index=False))
