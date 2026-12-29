"""Figures for the risk-study write-up, regenerated from the committed comparison tables.

  .venv/bin/python forecasting/risk_experiment/make_figures.py [dev|holdout]

Reads forecasting/risk_experiment/results/<period>/comparisons.csv; writes docs/figures/risk_<period>_*.png
and, for the holdout, docs/figures/holdout_overview.png (the README figure).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
USES = {"U1": "1-day VaR/ES (FZ0 loss)", "U3": "Min-variance portfolio (realized variance)", "U4": "Hedging with MX (hedged variance)"}
LABEL = {"rm": "RiskMetrics", "garch_t": "GARCH-t", "garch": "GARCH", "ewma": "EWMA", "ols_beta": "rolling OLS beta",
         "fhs_loghar_cal": "FHS log-HAR (cal.)", "mixeq_chr_N1ret": "Chronos + FHS log-HAR mix",
         "fac_chr_cal": "Chronos one-factor (cal.)", "fac_loghar_cal": "log-HAR one-factor (cal.)",
         "mixeq_chr_N4rv_cal": "Chronos + log-HAR mix (cal.)", "fac_chr": "Chronos one-factor", "fac_ewma_cal": "EWMA one-factor (cal.)",
         "fhs_loghar": "FHS log-HAR", "mixeq_chr_N4rv": "Chronos (5-day) + log-HAR mix",
         "mixeq_chr_Z3_cal": "Chronos + log-HAR mix (cal.)", "port_loghar": "log-HAR on portfolio RV",
         "mixeq_chr_F2ret": "LoRA Chronos + FHS log-HAR mix", "mixeq_chr_F2rv": "LoRA Chronos + log-HAR mix"}


def nice(arm: str, chronos: set | None = None) -> str:
    return LABEL.get(arm, arm)


def forest(C: pd.DataFrame, period: str, out: Path):
    """Loss difference (% of the reference's loss, 95% Newey-West CI) per use, pooled."""
    P = C[(C["regime"] == "pooled") & C["use"].isin(USES)]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6), sharey=False)
    for ax, (use, title) in zip(axes, USES.items()):
        d = P[P["use"] == use].reset_index(drop=True)
        chronos = {d["arm"].iloc[0]}
        y = range(len(d))[::-1]
        colors = ["#c0392b" if a in chronos else "#2c3e50" for a in d["arm"]]
        for yi, (_, r), col in zip(y, d.iterrows(), colors):
            ax.errorbar(r["diff_pct"], yi, xerr=[[r["diff_pct"] - r["lo_pct"]], [r["hi_pct"] - r["diff_pct"]]],
                        fmt="o", color=col, capsize=3)
        ax.axvline(0, color="grey", lw=1, ls="--")
        ax.set_yticks(list(y))
        ax.set_yticklabels([f"{nice(a, chronos)}\nvs {nice(r, chronos)}" for a, r in zip(d["arm"], d["ref"])], fontsize=7)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("loss difference, % (left = first arm better)", fontsize=8)
    fig.suptitle(f"Chronos vs classical risk models, MOEX {period} (95% CI)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / f"risk_{period}_forest.png", dpi=150)
    plt.close(fig)


def regimes(C: pd.DataFrame, period: str, out: Path):
    """Best Chronos arm vs best classical arm, pooled / calm / stress, as Newey-West t-statistics (scale-free,
    so dev and holdout are comparable; |t| > 1.96 is significant at 5% two-sided)."""
    first = C[C["use"].isin(USES)].groupby("use").head(1)[["use", "arm", "ref"]]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    offs = {"pooled": -0.2, "calm": 0.0, "stress": 0.2}
    cols = {"pooled": "#2c3e50", "calm": "#27ae60", "stress": "#c0392b"}
    for i, (_, r) in enumerate(first.iterrows()):
        for reg, o in offs.items():
            x = C[(C["use"] == r["use"]) & (C["arm"] == r["arm"]) & (C["ref"] == r["ref"]) & (C["regime"] == reg)].iloc[0]
            t = x["diff_pct"] / ((x["hi_pct"] - x["lo_pct"]) / (2 * 1.96))
            ax.bar(i + o, t, width=0.18, color=cols[reg], label=reg if i == 0 else None)
    for y in (-1.96, 1.96):
        ax.axhline(y, color="grey", lw=0.8, ls=":")
    ax.axhline(0, color="grey", lw=1)
    ax.set_xticks(range(len(first)))
    ax.set_xticklabels([f"{u}\n{nice(a)}\nvs {nice(b)}" for u, a, b in first.itertuples(index=False)], fontsize=7)
    ax.set_ylabel("t-statistic of the loss difference\n(below 0 = Chronos better; dotted = ±1.96)", fontsize=8)
    ax.set_title(f"Best Chronos vs best classical by regime, MOEX {period}", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / f"risk_{period}_regimes.png", dpi=150)
    plt.close(fig)


def overview(C: pd.DataFrame, out: Path):
    """README figure: the frozen Chronos arm against each classical model, holdout, 95% intervals. The first row
    of each use is the best classical model."""
    uses = {"U1": "Value at risk (VaR/ES)", "U3": "Minimum-variance portfolio", "U4": "Hedging with index futures"}
    ink, sub = "#1b2733", "#4c5a67"
    P = C[(C["regime"] == "pooled") & C["use"].isin(uses)]
    with plt.rc_context({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
                         "text.color": ink, "axes.labelcolor": sub, "xtick.color": sub, "ytick.color": ink}):
        fig, axes = plt.subplots(1, 3, figsize=(12, 3.1))
        for ax, (use, title) in zip(axes, uses.items()):
            d = P[P["use"] == use].reset_index(drop=True)
            y = [2 - i for i in range(len(d))]
            for yi, r in zip(y, d.itertuples()):
                ax.plot([r.lo_pct, r.hi_pct], [yi, yi], color="#257de0", lw=2.5, solid_capstyle="round")
                ax.plot(r.diff_pct, yi, "o", color="#257de0", ms=8)
            ax.axvline(0, color=ink, lw=1.2)
            lim = 1.1 * max(d["lo_pct"].abs().max(), d["hi_pct"].abs().max())
            ax.set_xlim(-lim, lim)
            ax.set_ylim(-0.5, 2.5)
            ax.set_yticks(y)
            ax.set_yticklabels([LABEL[r] + ("\n(best classical)" if i == 0 else "") for i, r in enumerate(d["ref"])], fontsize=10.5)
            ax.set_title(title, fontsize=12.5, fontweight="bold", loc="left", pad=10)
            ax.set_xlabel("\u2190 Chronos better      loss, %      worse \u2192", fontsize=10)
            ax.tick_params(length=0)
            ax.grid(axis="x", color="#e6ebf0")
            ax.set_axisbelow(True)
            ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
        fig.tight_layout(w_pad=2.5)
        fig.savefig(out / "holdout_overview.png", dpi=180)
        plt.close(fig)


def main(period: str = "dev"):
    C = pd.read_csv(HERE / "results" / period / "comparisons.csv")
    out = ROOT / "docs" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    forest(C, period, out)
    regimes(C, period, out)
    if period == "holdout":
        overview(C, out)
    print("written:", sorted(p.name for p in out.glob(f"risk_{period}_*.png")))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dev")
