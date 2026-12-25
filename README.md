# Data Visualization with Matplotlib & Seaborn

An exploratory visual storytelling project analyzing 244 restaurant dining records (`tips.csv`) using Matplotlib and Seaborn with color-blind-friendly Okabe-Ito palettes, zero-anchored bar charts, finding-stated titles, explicit axis units, and a 2×2 executive dashboard (`150 DPI`).

## Project Structure

```text
matplotlib-seaborn-viz/
├── data/
│   └── tips.csv                                  # 244 dining records
├── notebooks/
│   └── tips_visualization.ipynb                  # Executed step-by-step visualization notebook
├── outputs/
│   ├── figures/
│   │   ├── 01_bill_and_tip_distributions.png     # Total bill & tip % histograms + KDE
│   │   ├── 02_category_bar_and_boxplots.png      # Zero-anchored day bar chart & tip box plots
│   │   ├── 03_bill_vs_tip_scatter.png            # Scatter plots + OLS trendlines
│   │   ├── 04_correlation_heatmap.png            # Annotated Pearson correlation matrix
│   │   └── 05_tips_dashboard_2x2.png             # Combined 2×2 executive dashboard (150 DPI)
│   └── tips_visualization.html                   # Standalone exported notebook HTML
├── reports/
│   └── viz_insights.md                           # Automated statistical summary & takeaways
├── src/
│   └── tips_viz/
│       ├── __init__.py
│       ├── data.py                               # Dataset loading, enrichment & summaries
│       ├── plots.py                              # Matplotlib & Seaborn chart generators
│       └── cli.py                                # CLI pipeline (`tips-viz`)
├── tests/
│   └── test_tips_viz.py                          # Unit & integration tests (`pytest`)
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Visualization Best Practices Applied

- **Question-to-chart alignment:** Histograms (`histplot` + KDE) for distributions, zero-anchored `barplot` (with 95% CI) and `boxplot` for group comparisons, `scatterplot` + `regplot` OLS lines for bivariate relationships, and annotated `heatmap` for multivariate correlations.
- **Honest scales & clean layout:** Every bar chart anchors its baseline strictly at `0`, every axis includes explicit units (`USD`, `%`, `Number of Meals`), and every figure uses `tight_layout()` at `150 DPI`.
- **Color-blind-safe design:** Uses the Okabe-Ito categorical palette (`#0072B2`, `#E69F00`, `#D55E00`, `#CC79A7`, `#009E73`) and diverging `PuOr` heatmap colormap centered at `0`, avoiding red/green pairings.

## Key Observed Insights & Chart Takeaways

1. **Bill & Tip Distributions (`01_bill_and_tip_distributions.png`):** Most total bills fall near the **`$17.80`** median (mean **`$19.79`**, IQR **`$10.78`**) with a right-skewed tail above `$40`, while tip percentages center tightly near **`15.47%`** (mean **`16.08%`**).
2. **Dining Day & Meal Time (`02_category_bar_and_boxplots.png`):** Sunday meals generate the highest average bills (**`$21.41`**) and tips (**`$3.26`**) compared with Thursday (**`$17.68`** bill, **`$2.77`** tip), while Dinner averages **`$20.80`** vs **`$17.17`** at Lunch.
3. **Bill Size vs. Tip (`03_bill_vs_tip_scatter.png`):** Larger bills drive larger dollar tips (**`r = 0.676`**) across both Lunch and Dinner, whereas tip percentage stays steady near **`15.5%`** with high-percentage outliers concentrated on smaller bills.
4. **Correlation Matrix (`04_correlation_heatmap.png`):** `total_bill` and `tip` share the strongest positive linear link (**`r = 0.676`**), followed by `total_bill` and `bill_per_person` (**`r = 0.648`**) and `total_bill` and party `size` (**`r = 0.598`**), while `tip_pct` correlates negatively with `total_bill` (**`r = -0.339`**).
5. **Combined 2×2 Dashboard (`05_tips_dashboard_2x2.png`):** Unites the bill histogram, zero-anchored day tip bar chart, meal-time scatter plot, and correlation heatmap in a single `150 DPI` visual summary.

## Quickstart

```powershell
# Generate all 5 charts and reports/viz_insights.md
.\.venv\Scripts\tips-viz.exe

# Run the test suite
.\.venv\Scripts\pytest.exe -v

# Execute the interactive notebook
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace notebooks\tips_visualization.ipynb
```
