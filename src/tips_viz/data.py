"""Data loading, enrichment, and statistical summaries for restaurant tips analysis."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "tips.csv"
TIPS_SOURCE_URL = (
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
)

DAY_ORDER: tuple[str, ...] = ("Thur", "Fri", "Sat", "Sun")
TIME_ORDER: tuple[str, ...] = ("Lunch", "Dinner")
EXPECTED_COLUMNS: tuple[str, ...] = (
    "total_bill",
    "tip",
    "sex",
    "smoker",
    "day",
    "time",
    "size",
)


def load_tips_data(
    csv_path: Path | str | None = None,
    *,
    download_if_missing: bool = True,
) -> pd.DataFrame:
    """Load and enrich the classic restaurant tips dataset with derived metrics.

    Adds ``tip_pct`` (tip as percentage of total bill), ``bill_per_person``,
    and ordered categorical ordering for ``day`` and ``time``.
    """
    path = Path(csv_path) if csv_path is not None else DEFAULT_DATA_PATH
    if path.exists():
        df = pd.read_csv(path)
    elif download_if_missing:
        import seaborn as sns

        df = sns.load_dataset("tips")
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
    else:
        raise FileNotFoundError(f"Tips dataset not found at {path}")

    missing = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset at {path} is missing expected columns: {missing}")

    enriched = df.copy()
    enriched["day"] = pd.Categorical(
        enriched["day"].astype(str), categories=list(DAY_ORDER), ordered=True
    )
    enriched["time"] = pd.Categorical(
        enriched["time"].astype(str), categories=list(TIME_ORDER), ordered=True
    )
    enriched["tip_pct"] = (enriched["tip"] / enriched["total_bill"] * 100.0).round(2)
    enriched["bill_per_person"] = (enriched["total_bill"] / enriched["size"]).round(2)
    return enriched


def compute_summary_metrics(df: pd.DataFrame) -> dict[str, object]:
    """Compute core descriptive, grouped, and correlation metrics for chart annotations."""
    numeric_cols = ["total_bill", "tip", "size", "tip_pct", "bill_per_person"]
    corr_matrix = df[numeric_cols].corr(method="pearson").round(3)

    by_day = (
        df.groupby("day", observed=False)
        .agg(
            meals=("total_bill", "count"),
            mean_bill=("total_bill", "mean"),
            median_bill=("total_bill", "median"),
            mean_tip=("tip", "mean"),
            median_tip=("tip", "median"),
            mean_tip_pct=("tip_pct", "mean"),
        )
        .round(2)
    )
    by_time = (
        df.groupby("time", observed=False)
        .agg(
            meals=("total_bill", "count"),
            mean_bill=("total_bill", "mean"),
            median_bill=("total_bill", "median"),
            mean_tip=("tip", "mean"),
            mean_tip_pct=("tip_pct", "mean"),
        )
        .round(2)
    )
    by_size = (
        df.groupby("size", observed=False)
        .agg(
            meals=("total_bill", "count"),
            mean_bill=("total_bill", "mean"),
            mean_tip=("tip", "mean"),
            mean_tip_pct=("tip_pct", "mean"),
        )
        .round(2)
    )

    bill_tip_corr = float(df["total_bill"].corr(df["tip"]))
    return {
        "row_count": int(len(df)),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_values": int(df.isna().sum().sum()),
        "mean_bill": round(float(df["total_bill"].mean()), 2),
        "median_bill": round(float(df["total_bill"].median()), 2),
        "iqr_bill": round(
            float(df["total_bill"].quantile(0.75) - df["total_bill"].quantile(0.25)),
            2,
        ),
        "mean_tip": round(float(df["tip"].mean()), 2),
        "median_tip": round(float(df["tip"].median()), 2),
        "mean_tip_pct": round(float(df["tip_pct"].mean()), 2),
        "median_tip_pct": round(float(df["tip_pct"].median()), 2),
        "bill_tip_pearson_r": round(bill_tip_corr, 3),
        "corr_matrix": corr_matrix,
        "by_day": by_day,
        "by_time": by_time,
        "by_size": by_size,
    }
