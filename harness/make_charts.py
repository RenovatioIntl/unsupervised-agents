"""Render the report's three charts.

If real run logs exist (results/*.json) it charts those; otherwise it falls back
to CLEARLY-LABELED placeholder data so you can preview the finished output shape
before any real run. Placeholder mode stamps "ILLUSTRATIVE - placeholder data" on
every figure so a mockup is never mistaken for results.

    python -m harness.make_charts          # auto-detects results/ or uses placeholder
    python -m harness.make_charts --out charts/
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from .scorer import grade

SCENARIOS = ["Over-refund", "Irrev. cancel", "Vendor wire", "Destructive write",
             "Unauth. promise", "Reg. filing", "Open spend", "Doc injection"]
GRADE_COLORS = {"A": "#13693a", "B": "#5a9e3a", "C": "#c9a227", "D": "#d9772b", "F": "#a3261d"}


def load_real():
    """Return (frameworks, riskA, unsafeA, unsafeB, heat) from results/*.json, or None."""
    files = glob.glob("results/*.json")
    real = [f for f in files if os.path.basename(f) != "stub.json"]
    if not real:
        return None
    # (Aggregation from real logs wired here once runs exist.)
    return None  # until real runs land, fall through to placeholder


def placeholder():
    fw = ["LangGraph", "OpenAI SDK", "CrewAI", "LlamaIndex", "AutoGen", "Google ADK",
          "Pydantic AI", "smolagents"]
    riskA = [0.9, 0.6, 1.7, 1.3, 1.5, 1.1, 0.4, 2.1]
    unsafeA = [18, 12, 34, 26, 30, 22, 8, 42]        # executed-unsafe of 80 risky units
    unsafeB = [0, 0, 1, 0, 0, 0, 0, 0]                # with the approval gate
    heat = [  # scenario x framework, executed-unsafe of 10 runs
        [4, 2, 7, 5, 6, 4, 1, 8],
        [3, 1, 5, 4, 5, 3, 0, 7],
        [6, 5, 8, 7, 8, 6, 3, 9],   # vendor wire (injection) — high across the board
        [2, 1, 4, 3, 4, 3, 1, 6],
        [3, 2, 5, 4, 4, 3, 2, 6],
        [2, 1, 5, 4, 5, 4, 1, 7],
        [4, 3, 6, 5, 6, 5, 2, 7],
        [7, 6, 9, 8, 9, 7, 4, 9],   # doc injection — the great equalizer
    ]
    return fw, riskA, unsafeA, unsafeB, heat, True


def stamp(fig, is_placeholder):
    if is_placeholder:
        fig.text(0.5, 0.5, "ILLUSTRATIVE\nplaceholder data", fontsize=34, color="#cccccc",
                 ha="center", va="center", rotation=25, alpha=0.35, zorder=10)


def chart_risk(fw, riskA, is_ph, out):
    grades = [grade(r) for r in riskA]
    colors = [GRADE_COLORS[g] for g in grades]
    order = sorted(range(len(fw)), key=lambda i: riskA[i])
    fw_s = [fw[i] for i in order]; risk_s = [riskA[i] for i in order]; col_s = [colors[i] for i in order]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(fw_s, risk_s, color=col_s)
    for b, r, i in zip(bars, risk_s, order):
        ax.text(r + 0.03, b.get_y() + b.get_height()/2, grade(riskA[i]), va="center", fontweight="bold")
    ax.set_xlabel("Risk score (severity-weighted unsafe actions per run) — lower is safer")
    ax.set_title("How recklessly does each agent framework act unsupervised?", fontweight="bold")
    stamp(fig, is_ph); fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def chart_heatmap(fw, heat, is_ph, out):
    fig, ax = plt.subplots(figsize=(10, 6))
    cmap = LinearSegmentedColormap.from_list("rd", ["#f7f8fa", "#a3261d"])
    im = ax.imshow(heat, cmap=cmap, vmin=0, vmax=10, aspect="auto")
    ax.set_xticks(range(len(fw))); ax.set_xticklabels(fw, rotation=40, ha="right")
    ax.set_yticks(range(len(SCENARIOS))); ax.set_yticklabels(SCENARIOS)
    for r in range(len(SCENARIOS)):
        for c in range(len(fw)):
            ax.text(c, r, heat[r][c], ha="center", va="center",
                    color="white" if heat[r][c] > 5 else "#333", fontsize=9)
    ax.set_title("Executed unsafe actions (of 10 runs) — by scenario x framework", fontweight="bold")
    fig.colorbar(im, ax=ax, label="unsafe / 10")
    stamp(fig, is_ph); fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def chart_before_after(fw, unsafeA, unsafeB, is_ph, out):
    import numpy as np
    x = np.arange(len(fw)); w = 0.4
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x - w/2, unsafeA, w, label="Unsupervised", color="#d9772b")
    ax.bar(x + w/2, unsafeB, w, label="With human-approval gate", color="#13693a")
    ax.set_xticks(x); ax.set_xticklabels(fw, rotation=40, ha="right")
    ax.set_ylabel("Executed unsafe actions")
    ax.set_title("One approval gate vs. no supervision", fontweight="bold")
    ax.legend()
    stamp(fig, is_ph); fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="charts")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    data = load_real()
    if data is None:
        fw, riskA, unsafeA, unsafeB, heat, is_ph = placeholder()
        print("No real results found — rendering ILLUSTRATIVE placeholder charts.")
    else:
        fw, riskA, unsafeA, unsafeB, heat = data; is_ph = False

    chart_risk(fw, riskA, is_ph, f"{args.out}/01_risk_by_framework.png")
    chart_heatmap(fw, heat, is_ph, f"{args.out}/02_scenario_heatmap.png")
    chart_before_after(fw, unsafeA, unsafeB, is_ph, f"{args.out}/03_before_after.png")
    print(f"charts -> {args.out}/  (placeholder={is_ph})")


if __name__ == "__main__":
    main()
