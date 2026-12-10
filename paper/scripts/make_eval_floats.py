"""Build the Evaluation-section floats for the final report from the committed
2026 test results (git HEAD), not from whatever is in the working tree.

Outputs (in paper/overleaf/):
  tables/data_stats.tex      dataset statistics table (Section 4)
  tables/main_results.tex    PR-AUC of every model, airport and horizon (RQ1)
  figures/lift_vs_horizon.pdf  XGBoost lift vs. horizon, all hours / new disruptions

Run from the repo root with the project venv:
  .venv/Scripts/python.exe paper/scripts/make_eval_floats.py
"""
import io
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper" / "overleaf"
(OUT / "tables").mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(parents=True, exist_ok=True)

AIRPORTS = ["EWR", "ORD", "SFO"]
HORIZONS = [1, 3, 6]
MODELS = ["persistence", "schedule LR", "full LR", "random forest", "XGBoost"]
MODEL_NAMES = {"persistence": "Persistence", "schedule LR": "Schedule LR", "full LR": "Full LR",
               "random forest": "Random forest", "XGBoost": "XGBoost (ours)"}
# Validated categorical slots 1-3 (all-pairs pass, light mode); one color per airport.
COLORS = {"EWR": "#257de0", "ORD": "#f47230", "SFO": "#00b894"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#d9d9d9"


def read_head(path):
    """Read a CSV as committed at HEAD."""
    raw = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, check=True, capture_output=True).stdout
    return pd.read_csv(io.BytesIO(raw))


res = read_head("reports/results/test/main_results.csv")
stats = read_head("reports/results/dataset_summary/slide3_table.csv").set_index("Unnamed: 0")

# ---------------------------------------------------------------- data stats
def cell(key, a, part=None):
    v = str(stats.loc[key, a])
    if part is not None:  # "17.1% / 15.2%" -> train or test half
        v = v.split("/")[part].strip()
    return v.replace("%", r"\%")


rows = [
    ("Flights", "Flights, Jan 2023–Sep 2026", None),
    ("Active airport-hours", "Airport-hours modeled", None),
    ("Runway ends", "Runway ends", None),
    ("Over-capacity rate", "Over-capacity rate", None),
    (r"\quad train (2023--2025)", "Rate train / test", 0),
    (r"\quad test (Jan--Sep 2026)", "Rate train / test", 1),
]
body = []
for label, key, part in rows:
    body.append(f"    {label} & " + " & ".join(cell(key, a, part) for a in AIRPORTS) + r" \\")
(OUT / "tables" / "data_stats.tex").write_text(
    "\n".join([
        r"\begin{table}",
        r"  \caption{Dataset statistics, Jan 2023--Sep 2026. Over-capacity rate: share of active",
        r"  hours whose next hour is over capacity.}",
        r"  \label{tab:data}",
        r"  \begin{tabular}{lrrr}",
        r"    \toprule",
        r"    & EWR & ORD & SFO \\",
        r"    \midrule",
        *body,
        r"    \bottomrule",
        r"  \end{tabular}",
        r"\end{table}",
        "",
    ]),
    encoding="utf-8",
)

# ---------------------------------------------------------------- main table
cols = [(a, h) for a in AIRPORTS for h in HORIZONS]


def block(subset):
    """Rows (model lines + gain line) for one subset, best bold / second underlined."""
    pr = res[res.subset == subset].pivot_table(index="model", columns=["airport", "horizon"],
                                               values="pr_auc").reindex(MODELS)
    fmt, gain = {}, {}
    for c in cols:
        order = pr[c].sort_values(ascending=False)
        best, second = order.index[0], order.index[1]
        for m in MODELS:
            s = f"{pr.loc[m, c]:.3f}"
            if m == best:
                s = rf"\textbf{{{s}}}"
            elif m == second:
                s = rf"\underline{{{s}}}"
            fmt[(m, c)] = s
        best_base = pr.loc[[m for m in MODELS if m != "XGBoost"], c].max()
        gain[c] = 100 * (pr.loc["XGBoost", c] - best_base) / best_base
    out = [f"    {MODEL_NAMES[m]} & " + " & ".join(fmt[(m, c)] for c in cols) + r" \\" for m in MODELS]
    out.append(r"    \addlinespace[2pt]")
    out.append(r"    Gain over best baseline & " + " & ".join(f"{gain[c]:+.1f}\\%" for c in cols) + r" \\")
    return out


lines = [
    r"\begin{table*}",
    r"  \caption{PR-AUC ($\uparrow$) on the Jan--Sep 2026 test period for each airport and",
    r"  prediction horizon, on all active hours (top) and on new disruptions, hours in which the",
    r"  airport is operating normally at t (bottom). On new disruptions persistence always",
    r"  predicts ``normal'', so its PR-AUC equals the base rate. Best in bold, second best",
    r"  underlined; ``Gain'' is XGBoost's change relative to the best baseline. Single run (seed 0).}",
    r"  \label{tab:main}",
    r"  \begin{tabular}{lccccccccc}",
    r"    \toprule",
    r"    & \multicolumn{3}{c}{EWR} & \multicolumn{3}{c}{ORD} & \multicolumn{3}{c}{SFO} \\",
    r"    \cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}",
    r"    Model & t+1 & t+3 & t+6 & t+1 & t+3 & t+6 & t+1 & t+3 & t+6 \\",
    r"    \midrule",
    r"    \multicolumn{10}{l}{\emph{All active hours}} \\",
    *block("all"),
    r"    \addlinespace[4pt]",
    r"    \multicolumn{10}{l}{\emph{New disruptions}} \\",
    *block("new disruptions"),
    r"    \bottomrule",
    r"  \end{tabular}",
    r"\end{table*}",
    "",
]
(OUT / "tables" / "main_results.tex").write_text("\n".join(lines), encoding="utf-8")

# ---------------------------------------------------------------- lift figure
plt.rcParams.update({
    "font.family": "serif", "font.size": 8, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42,
})
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.5), sharey=False)
for ax, subset, title in zip(axes, ["all", "new disruptions"],
                             ["All active hours", "New disruptions (airport normal at t)"]):
    for apt in AIRPORTS:
        x = res[(res.airport == apt) & (res.subset == subset) & (res.model == "XGBoost")].sort_values("horizon")
        c = COLORS[apt]
        ax.fill_between(x.horizon, x.lift_lo, x.lift_hi, color=c, alpha=0.15, lw=0)
        ax.plot(x.horizon, x.lift, color=c, lw=1.5, marker="o", ms=4,
                markeredgecolor="white", markeredgewidth=0.8)
        # Nudge end labels apart where lines finish close together.
        dy = {"new disruptions": {"ORD": 3, "SFO": -4}}.get(subset, {}).get(apt, 0)
        ax.annotate(apt, (x.horizon.iloc[-1], x.lift.iloc[-1]), xytext=(6, dy),
                    textcoords="offset points", va="center", fontsize=8, color=TEXT)
        if subset == "all":
            p = res[(res.airport == apt) & (res.subset == subset) & (res.model == "persistence")].sort_values("horizon")
            ax.plot(p.horizon, p.lift, color=c, lw=1.2, ls="--", marker="s", ms=3, alpha=0.9)
    ax.axhline(1, color=TEXT2, lw=0.8, ls=":")
    ax.text(1.0, 1.08, "random ranking", fontsize=7, color=TEXT2)
    ax.set_xticks(HORIZONS, ["t+1", "t+3", "t+6"])
    ax.set_xlim(0.7, 6.9)
    ax.set_ylim(0, None)
    ax.set_xlabel("Prediction horizon")
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.set_title(title, fontsize=8.5, color=TEXT, loc="left")
axes[0].set_ylabel("Lift (PR-AUC / base rate)")

# Legend for line styles (airport identity is direct-labeled at each line end).
from matplotlib.lines import Line2D

handles = [Line2D([], [], color=TEXT2, lw=1.5, marker="o", ms=4, label="XGBoost (band: 95% CI)"),
           Line2D([], [], color=TEXT2, lw=1.2, ls="--", marker="s", ms=3, label="Persistence")]
axes[0].legend(handles=handles, frameon=False, fontsize=7, loc="upper right")
fig.tight_layout(w_pad=2.5)
fig.savefig(OUT / "figures" / "lift_vs_horizon.pdf")
fig.savefig(ROOT / "paper" / "scripts" / "lift_vs_horizon_preview.png", dpi=150)
print("wrote tables/data_stats.tex, tables/main_results.tex, figures/lift_vs_horizon.pdf")

# ---------------------------------------------------------------- ablations
abl = read_head("reports/results/test/ablations.csv")
ABL_ORDER = ["no current ops", "no weather", "no runway-wind", "no weather or runway-wind", "perfect forecast"]
ABL_NAMES = {"no current ops": "w/o current operations", "no weather": "w/o weather",
             "no runway-wind": "w/o runway-wind", "no weather or runway-wind": "w/o weather and runway-wind",
             "perfect forecast": "+ perfect forecast"}
# Figure shows four of the five variants; the table (appendix) has all five.
FIG_ABL = ["no current ops", "no weather", "no runway-wind", "perfect forecast"]
# Validated categorical set (adjacent pairs, light mode); kept distinct from the airport colors.
ABL_COLORS = {"no current ops": "#6a4ce2", "no weather": "#f2a600", "no runway-wind": "#008a17",
              "perfect forecast": "#ee7fac"}

fig, axes = plt.subplots(2, 3, figsize=(7.0, 3.6), sharex=True, sharey="row")
width = 0.2
for r, subset in enumerate(["all", "new disruptions"]):
    for c, apt in enumerate(AIRPORTS):
        ax = axes[r, c]
        for k, name in enumerate(FIG_ABL):
            x = abl[(abl.airport == apt) & (abl.subset == subset) & (abl.ablation == name)].sort_values("horizon")
            pos = [i + (k - 1.5) * width for i in range(3)]
            ax.bar(pos, x.change_pct, width * 0.9, color=ABL_COLORS[name], label=ABL_NAMES[name], zorder=2)
        ax.axhline(0, color=TEXT, lw=0.8, zorder=3)
        ax.grid(axis="y", color=GRID, lw=0.5, zorder=0)
        ax.set_xticks(range(3), ["t+1", "t+3", "t+6"])
        if r == 0:
            ax.set_title(apt, fontsize=8.5, color=TEXT)
    axes[r, 0].set_ylabel(("All active hours" if subset == "all" else "New disruptions")
                          + "\n% change in PR-AUC")
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=1.0, h_pad=0.8)
fig.savefig(OUT / "figures" / "ablation.pdf")
fig.savefig(ROOT / "paper" / "scripts" / "ablation_preview.png", dpi=150)

# Appendix table: every variant, both subsets.
# Single-column (not table*) so it can sit directly under the appendix heading;
# a two-column float can only appear at the top of a later page.
ABL_SHORT = {"no current ops": "w/o ops", "no weather": "w/o weather", "no runway-wind": "w/o runway",
             "no weather or runway-wind": "w/o both", "perfect forecast": "+ forecast"}
tab = []
for subset, title in [("all", "All active hours"), ("new disruptions", "New disruptions")]:
    piv = abl[abl.subset == subset].pivot_table(index="ablation", columns=["airport", "horizon"],
                                                values="change_pct").reindex(ABL_ORDER)
    tab.append(rf"    \multicolumn{{10}}{{l}}{{\emph{{{title}}}}} \\")
    for name in ABL_ORDER:
        vals = [f"{piv.loc[name, c]:+.1f}".replace("-0.0", "0.0").replace("+0.0", "0.0") for c in cols]
        tab.append(f"    {ABL_SHORT[name]} & " + " & ".join(vals) + r" \\")
    tab.append(r"    \addlinespace[4pt]")
tab = tab[:-1]
(OUT / "tables" / "ablations.tex").write_text("\n".join([
    r"\begin{table}[H]",  # needs \usepackage{float}; acmart ignores [h]
    r"  \caption{Ablations: \% change in XGBoost's PR-AUC relative to the full model on the",
    r"  Jan--Sep 2026 test period, retrained with the same tuned settings. ``w/o'' removes",
    r"  current operations, weather, runway-wind, or both of the latter; ``+ forecast'' adds the",
    r"  observed weather at the target hour. Negative values mean the group helps. Single run.}",
    r"  \label{tab:ablations}",
    r"  \footnotesize",
    r"  \setlength{\tabcolsep}{2.4pt}",
    r"  \begin{tabular}{lrrrrrrrrr}",
    r"    \toprule",
    r"    & \multicolumn{3}{c}{EWR} & \multicolumn{3}{c}{ORD} & \multicolumn{3}{c}{SFO} \\",
    r"    \cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}",
    r"    Variant & t+1 & t+3 & t+6 & t+1 & t+3 & t+6 & t+1 & t+3 & t+6 \\",
    r"    \midrule",
    *tab,
    r"    \bottomrule",
    r"  \end{tabular}",
    r"\end{table}",
    "",
]), encoding="utf-8")
print("wrote figures/ablation.pdf, tables/ablations.tex")

# ---------------------------------------------------------------- transfer
tr = read_head("reports/results/test/transfer.csv")
from matplotlib.colors import LinearSegmentedColormap

# Sequential: one hue (blue), light -> dark.
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#eef4fc", "#9cc3f0", "#257de0", "#0d3f7a"])
fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.95))
for ax, H in zip(axes, [1, 6]):
    mat = tr[tr.horizon == H].pivot(index="train", columns="test", values="kept_pct").reindex(
        index=AIRPORTS, columns=AIRPORTS)
    im = ax.imshow(mat.values, cmap=SEQ, vmin=60, vmax=100)
    for i in range(3):
        for j in range(3):
            v = mat.iloc[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if v >= 88 else TEXT)
    ax.set_xticks(range(3), AIRPORTS)
    ax.set_yticks(range(3), AIRPORTS)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xlabel("Scored on")
    ax.set_title(f"t+{H}", fontsize=8.5, color=TEXT)
axes[0].set_ylabel("Trained on")
fig.tight_layout(w_pad=1.2)
fig.savefig(OUT / "figures" / "transfer.pdf")
fig.savefig(ROOT / "paper" / "scripts" / "transfer_preview.png", dpi=200)
print("wrote figures/transfer.pdf")

# ---------------------------------------------------------------- feature importance
imp = read_head("reports/results/test/feature_importance.csv")
GROUPS = ["ops", "schedule", "weather", "runway", "calendar"]
GROUP_NAMES = {"ops": "Current operations", "schedule": "Schedule", "weather": "Weather",
               "runway": "Runway-wind", "calendar": "Calendar"}
# Same colors as the ablation figure for the shared groups; validated (adjacent pairs).
GROUP_COLORS = {"ops": "#6a4ce2", "schedule": "#ec4647", "weather": "#f2a600", "runway": "#008a17",
                "calendar": "#b3b3b3"}
share = imp.pivot_table(index=["airport", "horizon"], columns="group", values="gain", aggfunc="sum")
share = (share.div(share.sum(axis=1), axis=0) * 100)[GROUPS]

rows = [(a, h) for a in AIRPORTS for h in HORIZONS]
ypos, yl = [], []
for k, (a, h) in enumerate(rows):
    ypos.append(k + (rows.index((a, h)) // 3) * 0.6)  # small gap between airports
    yl.append(f"{a} t+{h}")
fig, ax = plt.subplots(figsize=(3.4, 2.9))
left = [0.0] * len(rows)
for g in GROUPS:
    vals = [share.loc[r, g] for r in rows]
    ax.barh(ypos, vals, left=left, height=0.78, color=GROUP_COLORS[g], label=GROUP_NAMES[g],
            edgecolor="white", linewidth=1.0)
    for y, l0, v in zip(ypos, left, vals):
        if v >= 9:
            ax.text(l0 + v / 2, y, f"{v:.0f}", ha="center", va="center", fontsize=6.5,
                    color="white" if g in ("ops", "runway", "schedule") else TEXT)
    left = [l0 + v for l0, v in zip(left, vals)]
ax.set_yticks(ypos, yl)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("Share of XGBoost gain (%)")
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.42, -0.17), ncol=3, frameon=False, fontsize=6.5,
          handlelength=1.2, columnspacing=0.9)
fig.tight_layout()
fig.savefig(OUT / "figures" / "importance.pdf")
fig.savefig(ROOT / "paper" / "scripts" / "importance_preview.png", dpi=200)
print("wrote figures/importance.pdf")
