"""
SkillMatchAI Fairness & Bias Audit Module
Analyzes recruitment selection rates across candidate groups using Pandas
(with a pure-Python fallback if native Cython DLLs are blocked by host policy)
and generates dark-themed Matplotlib analytics charts.

LIMITATIONS & ETHICS NOTICE:
Statistical parity and Disparate Impact checks highlight potential selection
disparities in demonstration or historical records. They support human oversight
and NEVER guarantee bias-free recruitment.
"""

from collections import defaultdict
import os
from pathlib import Path
import tempfile

# Ensure Matplotlib uses headless Agg backend and a writable config/cache dir
os.environ.setdefault("MPLBACKEND", "Agg")
_mpl_cache = Path(tempfile.gettempdir()) / "skillmatchai_mpl"
_mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_mpl_cache))

FAIRNESS_DISCLAIMER = (
    "Fairness metrics are computed on demonstration / recorded selection outcomes to surface "
    "statistical disparities (such as failing the 80% Disparate Impact rule). This audit assists "
    "human reviewers and never claims or guarantees completely bias-free recruitment."
)


def _aggregate_with_pandas(records):
    import pandas as pd

    df = pd.DataFrame(records)
    grouped = (
        df.groupby("candidate_group", as_index=False)
        .agg(
            total_applicants=("selected", "count"),
            selected_count=("selected", "sum"),
            avg_match_score=("match_score", "mean"),
        )
    )
    grouped["selection_rate"] = (grouped["selected_count"] / grouped["total_applicants"]) * 100.0
    return grouped.to_dict(orient="records")


def _aggregate_with_stdlib(records):
    buckets = defaultdict(lambda: {"total": 0, "selected": 0, "score_sum": 0.0})
    for row in records:
        grp = row["candidate_group"]
        buckets[grp]["total"] += 1
        buckets[grp]["selected"] += int(row["selected"])
        buckets[grp]["score_sum"] += float(row["match_score"])

    rows = []
    for grp, stats in buckets.items():
        total = stats["total"]
        selected = stats["selected"]
        rows.append({
            "candidate_group": grp,
            "total_applicants": total,
            "selected_count": selected,
            "avg_match_score": stats["score_sum"] / total if total else 0.0,
            "selection_rate": (selected / total) * 100.0 if total else 0.0,
        })
    return rows


def analyze_fairness(records):
    """
    Compute per-group selection rates, average ML scores, and Disparate Impact Ratio
    against the highest-selected group (80% four-fifths rule).
    """
    if not records:
        return {
            "groups": [],
            "overall_selection_rate": 0.0,
            "total_records": 0,
            "lowest_di_ratio": 1.0,
            "flagged_groups": [],
            "engine_used": "None",
            "disclaimer": FAIRNESS_DISCLAIMER,
        }

    engine_used = "Pandas"
    try:
        raw_groups = _aggregate_with_pandas(records)
    except Exception:
        engine_used = "Python Standard Analytics"
        raw_groups = _aggregate_with_stdlib(records)

    raw_groups.sort(key=lambda g: g["selection_rate"], reverse=True)
    max_rate = max((g["selection_rate"] for g in raw_groups), default=0.0)

    groups = []
    flagged_groups = []
    lowest_di = 1.0

    for g in raw_groups:
        sel_rate = round(float(g["selection_rate"]), 1)
        avg_score = round(float(g["avg_match_score"]), 1)
        di_ratio = round((g["selection_rate"] / max_rate), 2) if max_rate > 0 else 1.0
        lowest_di = min(lowest_di, di_ratio)
        is_flagged = di_ratio < 0.80
        if is_flagged:
            flagged_groups.append(g["candidate_group"])

        groups.append({
            "candidate_group": g["candidate_group"],
            "total_applicants": int(g["total_applicants"]),
            "selected_count": int(g["selected_count"]),
            "selection_rate": sel_rate,
            "avg_match_score": avg_score,
            "disparate_impact_ratio": di_ratio,
            "status": "Review Needed (< 0.80 DI)" if is_flagged else "Within 80% Benchmark",
            "is_flagged": is_flagged,
        })

    total_records = sum(g["total_applicants"] for g in groups)
    total_selected = sum(g["selected_count"] for g in groups)
    overall_rate = round((total_selected / total_records) * 100.0, 1) if total_records else 0.0

    return {
        "groups": groups,
        "overall_selection_rate": overall_rate,
        "total_records": total_records,
        "lowest_di_ratio": round(lowest_di, 2),
        "flagged_groups": flagged_groups,
        "engine_used": engine_used,
        "disclaimer": FAIRNESS_DISCLAIMER,
    }


def generate_fairness_chart(groups, output_path):
    """Render a dark-navy Matplotlib grouped bar chart for selection rate vs avg ML score."""
    if not groups:
        return False

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    labels = [g["candidate_group"] for g in groups]
    selection_rates = [g["selection_rate"] for g in groups]
    avg_scores = [g["avg_match_score"] for g in groups]

    x = np.arange(len(labels))
    width = 0.34

    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=130)
    fig.patch.set_facecolor("#0d1530")
    ax.set_facecolor("#121d3c")

    bars1 = ax.bar(x - width / 2, selection_rates, width, label="Selection Rate (%)", color="#5ee7ff")
    bars2 = ax.bar(x + width / 2, avg_scores, width, label="Avg ML Match Score (%)", color="#7c83ff")

    ax.set_ylabel("Percentage (%)", color="#cbd5f5", fontsize=10)
    ax.set_title("Fairness Audit: Selection Rate vs. Average ML Score by Group", color="#f4f7ff", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, color="#cbd5f5", fontsize=9.5)
    ax.set_ylim(0, 105)
    ax.tick_params(axis="y", colors="#cbd5f5")
    ax.grid(axis="y", linestyle="--", alpha=0.2, color="#7c83ff")

    for spine in ax.spines.values():
        spine.set_color("#2e3f6e")

    for bar in list(bars1) + list(bars2):
        h = bar.get_height()
        ax.annotate(
            f"{h:.1f}%",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            color="#f4f7ff",
            fontsize=8.5,
        )

    legend = ax.legend(facecolor="#080d20", edgecolor="#33466f", labelcolor="#f4f7ff", fontsize=9)
    legend.get_frame().set_alpha(0.9)

    plt.tight_layout()
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out_file), facecolor=fig.get_facecolor())
    plt.close(fig)
    return True
