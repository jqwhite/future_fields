"""Render the current report figures from the corrected repository outputs."""
from pathlib import Path
import sys

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

from recompute_future_scores import COMPONENTS, JACCARD, OVERLAP, SCENARIOS, load_score

ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
FIELDS = ROOT / "data/fields"
SCORES = ROOT / "data/scores"
OUT = ROOT / "docs/images/corrected"
OUT.mkdir(exist_ok=True, parents=True)
f = gpd.read_parquet(FIELDS / "csb_sample_with_final_data.parquet")
a = pd.read_parquet(FIELDS / "csb_sample_with_actual_crop_scores.parquet")
suitability = LinearSegmentedColormap.from_list("suitability", ["firebrick", "white", "cornflowerblue"])
TITLES = ("Historical", "Mid-century · medium", "Mid-century · high")
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#21382a",
                     "axes.labelcolor": "#21382a", "axes.titlecolor": "#21382a",
                     "svg.hashsalt": "future-fields-correction"})


def save(fig, name):
    path = OUT / (name + ".svg")
    fig.savefig(path, bbox_inches="tight", facecolor="white", metadata={"Date": None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(fig)


def map_panel(data, name, colors=None, values=None, lo=None, hi=None, legend=None):
    fig, ax = plt.subplots(figsize=(5.5, 5.3), layout="constrained")
    ax.set_facecolor("#f5f4ee")
    ax.grid(color="#dbe0d7", linewidth=0.55, zorder=0)
    kwargs = dict(c=colors) if colors is not None else dict(c=values, cmap=suitability, vmin=lo, vmax=hi)
    m = ax.scatter(data.Longitude, data.Latitude, s=9, linewidth=.22,
                   edgecolor="#556657", rasterized=True, **kwargs)
    ax.set(xlim=(-115.1, -101.7), ylim=(31.1, 41.35), xlabel="Longitude", ylabel="Latitude",
           xticks=[-114, -111, -108, -105, -102], yticks=[32, 34, 36, 38, 40])
    ax.set_aspect(1 / np.cos(np.deg2rad(36)))
    if values is not None:
        fig.colorbar(m, ax=ax, orientation="horizontal", shrink=.75, pad=.13,
                     ticks=[0, .25, .5, .75, 1] if lo == 0 else None)
    if legend:
        handles = [Line2D([], [], marker="o", ls="", color=color, label=label) for label, color in legend]
        ax.legend(handles=handles, loc="lower right", fontsize=8)
    save(fig, name)


for j, scenario in enumerate(SCENARIOS[1:], start=1):
    map_panel(f, "suitable-" + str(j), colors=f[scenario + "_cropset_color"])
    colors = np.where(f[OVERLAP[j]], "#2c64b0", "#b95043")
    map_panel(f, "recorded-overlap-" + str(j), colors=colors,
              legend=(("At least one recorded crop", "#2c64b0"), ("No match", "#b95043")))
for j, name in enumerate(JACCARD):
    map_panel(f, "similarity-" + str(j), values=f[name], lo=0, hi=1)
for name in ["pH", "Photoperiod", "Climate_Zone", "Temperature", "Rainfall", "Hardiness", "Overall"]:
    limit = 6 if name == "Overall" else 1
    map_panel(a, "historical-" + name.lower(), values=a["Actual_historical_" + name], lo=-limit, hi=limit)

overall = load_score(SCORES / "score_matrix_overall_sum.nc")
components = {category: load_score(SCORES / ("score_matrix_" + key + ".nc")).sel(fields=overall.fields.values).values
              for category, key in COMPONENTS.items()}
components["Overall"] = overall.values
# Compare the distributions of scored field–crop pairs within each group.
# Record all translated crops, not just the best recorded crop shown in Figure 6.
f = f.set_index("CSBID").loc[overall.fields.values].reset_index()
recorded = [(i,k) for i, ids in enumerate(f.EcoCrop2016_2023) for k in ids if 0 <= k < len(overall.crops)]
fi, ci = np.array(recorded).T
for categories, filename in [(list(COMPONENTS), "component-distributions"), (["Overall"], "overall-distributions")]:
    fig, axes = plt.subplots(len(categories), 3, figsize=(10.4, 2.15 * len(categories)),
                             squeeze=False, layout="constrained")
    for n, category in enumerate(categories):
        values = components[category]
        limit = 6 if category == "Overall" else 1
        ticks = np.arange(-limit, limit+.1, .5)
        for j,s in enumerate(SCENARIOS):
            ax = axes[n,j]
            selected = values[fi,ci,j]
            tied_top = values[:,:,j][overall.values[:,:,j] == overall.values[:,:,j].max(axis=1)[:,None]]
            for group, offset, color in [(selected, -.105, "#b26a44"), (tied_top, .105, "#47795f")]:
                counts = np.array([(group == t).sum() for t in ticks])
                ax.bar(ticks + offset, counts/len(group), width=.20, color=color)
            ax.set_ylim(0, 1.04)
            ax.set_xlim(-limit-.45, limit+.45)
            ax.set_xticks(ticks[::4] if limit == 6 else ticks)
            if n == 0: ax.set_title(TITLES[j], fontsize=10)
            if j == 0: ax.set_ylabel(category.replace("_", " "), fontsize=9)
            ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("Score · brown: recorded crop candidates · green: tied top-ranked crops", fontsize=9)
    save(fig, filename)
