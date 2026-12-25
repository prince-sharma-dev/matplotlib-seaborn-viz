"""Markdown visualization insights generator and CLI runner."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from tips_viz.data import PROJECT_ROOT, compute_summary_metrics, load_tips_data
from tips_viz.plots import generate_all_visualizations


def _df_to_markdown(df: pd.DataFrame) -> str:
    table = df.reset_index()
    headers = [str(c) for c in table.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in table.iterrows():
        lines.append("| " + " | ".join(str(row[c]) for c in table.columns) + " |")
    return "\n".join(lines)


def build_insights_markdown(metrics: dict[str, object]) -> str:
    """Generate a data-verified Markdown summary with one-sentence chart takeaways."""
    by_day: pd.DataFrame = metrics["by_day"]  # type: ignore[assignment]
    by_time: pd.DataFrame = metrics["by_time"]  # type: ignore[assignment]
    corr_matrix: pd.DataFrame = metrics["corr_matrix"]  # type: ignore[assignment]

    sun_bill = float(by_day.loc["Sun", "mean_bill"])
    thur_bill = float(by_day.loc["Thur", "mean_bill"])
    sun_tip = float(by_day.loc["Sun", "mean_tip"])
    thur_tip = float(by_day.loc["Thur", "mean_tip"])
    dinner_bill = float(by_time.loc["Dinner", "mean_bill"])
    lunch_bill = float(by_time.loc["Lunch", "mean_bill"])

    lines = [
        "# Data Visualization Report: Restaurant Tips (Matplotlib & Seaborn)",
        "",
        "## Dataset & Quality Summary",
        f"- **Rows Analyzed:** `{metrics['row_count']}` meals",
        f"- **Missing Values:** `{metrics['missing_values']}`",
        f"- **Total Bill (USD):** Mean `${metrics['mean_bill']:.2f}`, Median `${metrics['median_bill']:.2f}`, IQR `${metrics['iqr_bill']:.2f}`",
        f"- **Tip (USD):** Mean `${metrics['mean_tip']:.2f}`, Median `${metrics['median_tip']:.2f}`",
        f"- **Tip Percentage (%):** Mean `{metrics['mean_tip_pct']:.2f}%`, Median `{metrics['median_tip_pct']:.2f}%`",
        "",
        "## Chart-by-Chart Takeaways",
        "1. **`01_bill_and_tip_distributions.png` (Histograms + KDE):** "
        f"Most restaurant bills fall around the `${metrics['median_bill']:.2f}` median with a right-skewed tail above `$40`, while tip percentages center tightly near `{metrics['median_tip_pct']:.2f}%`.",
        "2. **`02_category_bar_and_boxplots.png` (Zero-Anchored Bar Chart & Box Plots):** "
        f"Sunday meals average higher bills (`${sun_bill:.2f}`) and tips (`${sun_tip:.2f}`) than Thursday (`${thur_bill:.2f}` bill, `${thur_tip:.2f}` tip), and Dinner bills (`${dinner_bill:.2f}`) consistently exceed Lunch (`${lunch_bill:.2f}`).",
        "3. **`03_bill_vs_tip_scatter.png` (Scatter Plots + Regression Lines):** "
        f"Higher total bills strongly predict larger dollar tips (`r = {metrics['bill_tip_pearson_r']:.3f}`), whereas tip percentage stays near `{metrics['median_tip_pct']:.1f}%` across bill sizes with outliers concentrated on small bills.",
        "4. **`04_correlation_heatmap.png` (Correlation Matrix Heatmap):** "
        f"`total_bill` and `tip` share the strongest positive correlation (`r = {metrics['bill_tip_pearson_r']:.3f}`), followed by `total_bill` and `size`, while `tip_pct` shows weak negative correlation with `total_bill`.",
        "5. **`05_tips_dashboard_2x2.png` (2×2 Executive Dashboard at 150 DPI):** "
        "Combining the distribution histogram, zero-anchored day bar chart, meal-time scatter plot, and correlation heatmap provides a cohesive single-view visual story.",
        "",
        "## Summary by Day of Week",
        _df_to_markdown(by_day),
        "",
        "## Summary by Meal Time",
        _df_to_markdown(by_time),
        "",
        "## Pearson Correlation Matrix",
        _df_to_markdown(corr_matrix),
        "",
    ]
    return "\n".join(lines)


def run_pipeline(
    data_path: Path | str | None = None,
    figures_dir: Path | str | None = None,
    report_path: Path | str | None = None,
) -> dict[str, object]:
    """Load dataset, compute metrics, generate all 5 PNG charts, and write report."""
    df = load_tips_data(data_path)
    metrics = compute_summary_metrics(df)
    figs_dir = Path(figures_dir or (PROJECT_ROOT / "outputs" / "figures"))
    chart_paths = generate_all_visualizations(df, figs_dir)

    report_out = Path(report_path or (PROJECT_ROOT / "reports" / "viz_insights.md"))
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(build_insights_markdown(metrics), encoding="utf-8")

    return {
        "df": df,
        "metrics": metrics,
        "chart_paths": chart_paths,
        "report_path": report_out,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Matplotlib & Seaborn visualizations for Project 02."
    )
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=PROJECT_ROOT / "outputs" / "figures",
        help="Output directory for PNG charts.",
    )
    parser.add_argument(
        "--report-out",
        type=Path,
        default=PROJECT_ROOT / "reports" / "viz_insights.md",
        help="Output Markdown report path.",
    )
    args = parser.parse_args()

    result = run_pipeline(figures_dir=args.figures_dir, report_path=args.report_out)
    metrics = result["metrics"]
    print(f"Analyzed {metrics['row_count']} meals.")  # type: ignore[index]
    print(f"Saved {len(result['chart_paths'])} PNG figures.")  # type: ignore[arg-type]
    print(f"Report written to {result['report_path']}")


if __name__ == "__main__":
    main()
