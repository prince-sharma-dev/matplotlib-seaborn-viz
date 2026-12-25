"""Matplotlib and Seaborn Data Visualization package on restaurant tips."""

from tips_viz.data import DEFAULT_DATA_PATH, compute_summary_metrics, load_tips_data
from tips_viz.plots import generate_all_visualizations

__all__ = [
    "DEFAULT_DATA_PATH",
    "compute_summary_metrics",
    "generate_all_visualizations",
    "load_tips_data",
]
