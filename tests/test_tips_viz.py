"""Unit and integration tests for Project 02: Matplotlib & Seaborn visualizations."""

from __future__ import annotations

from pathlib import Path

from tips_viz.cli import run_pipeline
from tips_viz.data import DEFAULT_DATA_PATH, compute_summary_metrics, load_tips_data


def test_load_tips_data_schema_and_engineered_columns() -> None:
    df = load_tips_data(DEFAULT_DATA_PATH, download_if_missing=False)
    assert len(df) == 244
    for col in ("total_bill", "tip", "sex", "smoker", "day", "time", "size"):
        assert col in df.columns
    assert "tip_pct" in df.columns
    assert "bill_per_person" in df.columns
    assert int(df.isna().sum().sum()) == 0
    assert (df["tip_pct"] > 0).all()


def test_compute_summary_metrics_values() -> None:
    df = load_tips_data(DEFAULT_DATA_PATH, download_if_missing=False)
    metrics = compute_summary_metrics(df)

    assert metrics["row_count"] == 244
    assert metrics["missing_values"] == 0
    assert 0.5 < float(metrics["bill_tip_pearson_r"]) < 0.9  # type: ignore[arg-type]

    by_day = metrics["by_day"]
    assert list(by_day.index) == ["Thur", "Fri", "Sat", "Sun"]  # type: ignore[attr-defined]
    by_time = metrics["by_time"]
    assert list(by_time.index) == ["Lunch", "Dinner"]  # type: ignore[attr-defined]


def test_run_pipeline_generates_charts_and_report(tmp_path: Path) -> None:
    figures_dir = tmp_path / "figures"
    report_path = tmp_path / "viz_insights.md"

    result = run_pipeline(
        data_path=DEFAULT_DATA_PATH,
        figures_dir=figures_dir,
        report_path=report_path,
    )

    chart_paths = result["chart_paths"]
    assert isinstance(chart_paths, list) and len(chart_paths) == 5
    for chart in chart_paths:
        assert Path(chart).exists()
        assert Path(chart).stat().st_size > 10_000

    assert report_path.exists()
    content = report_path.read_text(encoding="utf-8")
    assert "Chart-by-Chart Takeaways" in content
    assert "05_tips_dashboard_2x2.png" in content
