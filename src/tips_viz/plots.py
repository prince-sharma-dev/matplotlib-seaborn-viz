"""Publication-grade Matplotlib & Seaborn charts with color-blind-safe palettes."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Okabe-Ito color-blind-friendly palette (avoids red/green pairings)
OKABE_ITO_BLUE = "#0072B2"
OKABE_ITO_ORANGE = "#D55E00"
OKABE_ITO_TEAL = "#009E73"
OKABE_ITO_AMBER = "#E69F00"
OKABE_ITO_PURPLE = "#CC79A7"

DAY_PALETTE: dict[str, str] = {
    "Thur": OKABE_ITO_BLUE,
    "Fri": OKABE_ITO_AMBER,
    "Sat": OKABE_ITO_ORANGE,
    "Sun": OKABE_ITO_PURPLE,
}
TIME_PALETTE: dict[str, str] = {
    "Lunch": OKABE_ITO_BLUE,
    "Dinner": OKABE_ITO_ORANGE,
}
SMOKER_PALETTE: dict[str, str] = {
    "No": OKABE_ITO_BLUE,
    "Yes": OKABE_ITO_AMBER,
}


DAY_FULL_NAMES: dict[str, str] = {
    "Thur": "Thursday",
    "Fri": "Friday",
    "Sat": "Saturday",
    "Sun": "Sunday",
}


def apply_chart_theme() -> None:
    """Configure consistent Matplotlib and Seaborn theme settings."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "figure.titlesize": 14,
            "figure.titleweight": "bold",
            "axes.edgecolor": "#CCCCCC",
            "text.parse_math": False,
        }
    )


def _annotate_bars_above_ci(
    ax: plt.Axes, fmt: str = "${:.2f}", pad: float = 0.45
) -> None:
    """Place bar value annotations cleanly above any error-bar caps."""
    for container in ax.containers:
        for bar in container:
            height = float(bar.get_height())
            cx = float(bar.get_x()) + float(bar.get_width()) / 2.0
            cap_top = height
            for line in ax.lines:
                xdata = line.get_xdata()
                ydata = line.get_ydata()
                if len(xdata) >= 2 and abs(float(xdata[0]) - cx) < 0.12:
                    cap_top = max(cap_top, float(max(ydata)))
            ax.text(
                cx,
                cap_top + pad,
                fmt.format(height),
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )


def plot_distributions(df: pd.DataFrame, output_path: Path) -> Path:
    """Plot histograms + KDE for Total Bill (USD) and Tip Percentage (%)."""
    apply_chart_theme()
    med_bill = float(df["total_bill"].median())
    mean_bill = float(df["total_bill"].mean())
    med_tip_pct = float(df["tip_pct"].median())

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    fig.suptitle("Distribution of Restaurant Bills and Tip Generosity")

    sns.histplot(
        data=df,
        x="total_bill",
        bins=20,
        kde=True,
        color=OKABE_ITO_BLUE,
        alpha=0.75,
        ax=axes[0],
    )
    axes[0].axvline(
        med_bill,
        color=OKABE_ITO_ORANGE,
        linestyle="--",
        linewidth=2,
        label=f"Median: ${med_bill:.2f}",
    )
    axes[0].axvline(
        mean_bill,
        color=OKABE_ITO_PURPLE,
        linestyle=":",
        linewidth=2,
        label=f"Mean: ${mean_bill:.2f}",
    )
    axes[0].set_ylim(bottom=0)
    axes[0].set_title(
        f"Most Total Bills Cluster Around ${med_bill:.2f} Median (Right-Skewed)"
    )
    axes[0].set_xlabel("Total Bill (USD)")
    axes[0].set_ylabel("Number of Meals")
    axes[0].legend()

    sns.histplot(
        data=df,
        x="tip_pct",
        bins=20,
        kde=True,
        color=OKABE_ITO_TEAL,
        alpha=0.75,
        ax=axes[1],
    )
    axes[1].axvline(
        med_tip_pct,
        color=OKABE_ITO_ORANGE,
        linestyle="--",
        linewidth=2,
        label=f"Median: {med_tip_pct:.1f}%",
    )
    axes[1].set_ylim(bottom=0)
    axes[1].set_title(f"Tip Rates Center Tightly Near {med_tip_pct:.1f}% Median")
    axes[1].set_xlabel("Tip Percentage (%)")
    axes[1].set_ylabel("Number of Meals")
    axes[1].legend()

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_categorical_comparisons(df: pd.DataFrame, output_path: Path) -> Path:
    """Plot zero-anchored day bar chart and tip box plots split by meal time."""
    apply_chart_theme()
    day_means = df.groupby("day", observed=False)["total_bill"].mean()
    thur_mean = float(day_means["Thur"])
    sun_mean = float(day_means["Sun"])

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.2))
    fig.suptitle("How Dining Day and Meal Time Shape Bills and Tips")

    # Left: Bar chart anchored strictly at 0
    sns.barplot(
        data=df,
        x="day",
        y="total_bill",
        hue="day",
        palette=DAY_PALETTE,
        dodge=False,
        width=0.55,
        legend=False,
        errorbar=("ci", 95),
        capsize=0.14,
        ax=axes[0],
    )
    axes[0].set_ylim(bottom=0, top=max(day_means) * 1.32)
    _annotate_bars_above_ci(axes[0], fmt="${:.2f}", pad=0.55)
    axes[0].set_title(
        f"Sunday Bills Average ${sun_mean:.2f} vs. ${thur_mean:.2f} on Thursday"
    )
    axes[0].set_xlabel("Day of Week")
    axes[0].set_ylabel("Mean Total Bill (USD)")

    # Right: Box plot by day and meal time
    sns.boxplot(
        data=df,
        x="day",
        y="tip",
        hue="time",
        palette=TIME_PALETTE,
        showfliers=True,
        ax=axes[1],
    )
    axes[1].set_ylim(bottom=0)
    axes[1].set_title("Weekend Dinner Service Yields Higher Tips and Upper Outliers")
    axes[1].set_xlabel("Day of Week")
    axes[1].set_ylabel("Tip Amount (USD)")
    axes[1].legend(title="Meal Time")

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_scatter_relationships(df: pd.DataFrame, output_path: Path) -> Path:
    """Plot scatter relationships for Bill vs Tip ($) and Bill vs Tip (%)."""
    apply_chart_theme()
    r_val = float(df["total_bill"].corr(df["tip"]))
    med_tip_pct = float(df["tip_pct"].median())

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.4))
    fig.suptitle("Bill Size Relationship With Dollar Tips vs. Tip Percentage")

    # Left: Total bill vs tip colored by time and sized by party size + OLS trendline
    sns.scatterplot(
        data=df,
        x="total_bill",
        y="tip",
        hue="time",
        size="size",
        sizes=(35, 190),
        palette=TIME_PALETTE,
        alpha=0.8,
        ax=axes[0],
    )
    for meal_time, color in TIME_PALETTE.items():
        subset = df[df["time"] == meal_time]
        sns.regplot(
            data=subset,
            x="total_bill",
            y="tip",
            scatter=False,
            ci=None,
            color=color,
            line_kws={"linewidth": 2.0, "linestyle": "--"},
            ax=axes[0],
        )
    axes[0].set_xlim(left=0)
    axes[0].set_ylim(bottom=0)
    axes[0].set_title(
        f"Bigger Bills Drive Larger Dollar Tips (r = {r_val:.2f}) Across Both Meals"
    )
    axes[0].set_xlabel("Total Bill (USD)")
    axes[0].set_ylabel("Tip Amount (USD)")
    axes[0].legend(title="Meal Time / Party Size", loc="upper left", fontsize=8.5)

    # Right: Total bill vs tip percentage colored by smoker status
    sns.scatterplot(
        data=df,
        x="total_bill",
        y="tip_pct",
        hue="smoker",
        palette=SMOKER_PALETTE,
        alpha=0.8,
        s=55,
        ax=axes[1],
    )
    axes[1].axhline(
        med_tip_pct,
        color=OKABE_ITO_ORANGE,
        linestyle="--",
        linewidth=1.8,
        label=f"Median ({med_tip_pct:.1f}%)",
    )
    axes[1].set_xlim(left=0)
    axes[1].set_ylim(bottom=0)
    axes[1].set_title(
        f"Tip Rate Hovers Near {med_tip_pct:.1f}% Across Bill Sizes (High Variance on Small Bills)"
    )
    axes[1].set_xlabel("Total Bill (USD)")
    axes[1].set_ylabel("Tip Percentage (%)")
    axes[1].legend(title="Smoker / Baseline")

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_correlation_heatmap(df: pd.DataFrame, output_path: Path) -> Path:
    """Plot annotated correlation heatmap across numeric bill and tip features."""
    apply_chart_theme()
    cols = ["total_bill", "tip", "size", "tip_pct", "bill_per_person"]
    labels = [
        "Total Bill ($)",
        "Tip ($)",
        "Party Size",
        "Tip (%)",
        "Bill / Person ($)",
    ]
    corr = df[cols].corr(method="pearson")
    corr.index = labels
    corr.columns = labels

    r_bill_tip = float(df["total_bill"].corr(df["tip"]))

    fig, ax = plt.subplots(figsize=(8.6, 6.8))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="PuOr",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.6,
        cbar_kws={"label": "Pearson Correlation (r)"},
        ax=ax,
    )
    ax.set_title(
        f"Total Bill Correlates Strongly With Tip (r = {r_bill_tip:.2f}) and Party Size"
    )

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def plot_combined_dashboard(df: pd.DataFrame, output_path: Path) -> Path:
    """Render a 2x2 executive visualization dashboard at 150 DPI."""
    apply_chart_theme()
    med_bill = float(df["total_bill"].median())
    r_bill_tip = float(df["total_bill"].corr(df["tip"]))
    day_tip_means = df.groupby("day", observed=False)["tip"].mean()

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5))
    fig.suptitle(
        "Restaurant Tips Dashboard: Distributions, Day Averages, Relationships & Correlations"
    )

    # Panel 1 (Top-Left): Histogram of total_bill
    sns.histplot(
        data=df,
        x="total_bill",
        bins=20,
        kde=True,
        color=OKABE_ITO_BLUE,
        alpha=0.75,
        ax=axes[0, 0],
    )
    axes[0, 0].axvline(
        med_bill,
        color=OKABE_ITO_ORANGE,
        linestyle="--",
        linewidth=1.8,
        label=f"Median: ${med_bill:.2f}",
    )
    axes[0, 0].set_ylim(bottom=0)
    axes[0, 0].set(
        title=f"Most Bills Fall Below $25 (Median ${med_bill:.2f})",
        xlabel="Total Bill (USD)",
        ylabel="Number of Meals",
    )
    axes[0, 0].legend()

    # Panel 2 (Top-Right): Zero-anchored bar chart of mean tip by day
    sns.barplot(
        data=df,
        x="day",
        y="tip",
        hue="day",
        palette=DAY_PALETTE,
        dodge=False,
        width=0.55,
        legend=False,
        errorbar=("ci", 95),
        capsize=0.14,
        ax=axes[0, 1],
    )
    axes[0, 1].set_ylim(bottom=0, top=max(day_tip_means) * 1.38)
    _annotate_bars_above_ci(axes[0, 1], fmt="${:.2f}", pad=0.1)
    top_tip_day = DAY_FULL_NAMES.get(
        str(day_tip_means.idxmax()), str(day_tip_means.idxmax())
    )
    top_tip_val = float(day_tip_means.max())
    axes[0, 1].set(
        title=f"{top_tip_day} Diners Leave Highest Average Tips (${top_tip_val:.2f})",
        xlabel="Day of Week",
        ylabel="Mean Tip (USD)",
    )

    # Panel 3 (Bottom-Left): Scatter plot of total_bill vs tip by meal time
    sns.scatterplot(
        data=df,
        x="total_bill",
        y="tip",
        hue="time",
        palette=TIME_PALETTE,
        alpha=0.8,
        s=55,
        ax=axes[1, 0],
    )
    sns.regplot(
        data=df,
        x="total_bill",
        y="tip",
        scatter=False,
        ci=None,
        color="#333333",
        line_kws={"linewidth": 1.8, "linestyle": "--"},
        ax=axes[1, 0],
    )
    axes[1, 0].set_xlim(left=0)
    axes[1, 0].set_ylim(bottom=0)
    axes[1, 0].set(
        title=f"Higher Bills Strongly Predict Higher Tips (r = {r_bill_tip:.2f})",
        xlabel="Total Bill (USD)",
        ylabel="Tip Amount (USD)",
    )
    axes[1, 0].legend(title="Meal Time")

    # Panel 4 (Bottom-Right): Annotated correlation heatmap
    corr_cols = ["total_bill", "tip", "size", "tip_pct"]
    corr_labels = ["Total Bill ($)", "Tip ($)", "Party Size", "Tip (%)"]
    corr = df[corr_cols].corr(method="pearson")
    corr.index = corr_labels
    corr.columns = corr_labels
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="PuOr",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        ax=axes[1, 1],
    )
    axes[1, 1].set_title(
        f"Total Bill & Tip Have Strongest Correlation (r = {r_bill_tip:.2f})"
    )

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def generate_all_visualizations(
    df: pd.DataFrame, figures_dir: Path
) -> list[Path]:
    """Generate and save all Project 02 Matplotlib and Seaborn charts."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    return [
        plot_distributions(df, figures_dir / "01_bill_and_tip_distributions.png"),
        plot_categorical_comparisons(
            df, figures_dir / "02_category_bar_and_boxplots.png"
        ),
        plot_scatter_relationships(df, figures_dir / "03_bill_vs_tip_scatter.png"),
        plot_correlation_heatmap(df, figures_dir / "04_correlation_heatmap.png"),
        plot_combined_dashboard(df, figures_dir / "05_tips_dashboard_2x2.png"),
    ]
