# Data Visualization Report: Restaurant Tips (Matplotlib & Seaborn)

## Dataset & Quality Summary
- **Rows Analyzed:** `244` meals
- **Missing Values:** `0`
- **Total Bill (USD):** Mean `$19.79`, Median `$17.80`, IQR `$10.78`
- **Tip (USD):** Mean `$3.00`, Median `$2.90`
- **Tip Percentage (%):** Mean `16.08%`, Median `15.47%`

## Chart-by-Chart Takeaways
1. **`01_bill_and_tip_distributions.png` (Histograms + KDE):** Most restaurant bills fall around the `$17.80` median with a right-skewed tail above `$40`, while tip percentages center tightly near `15.47%`.
2. **`02_category_bar_and_boxplots.png` (Zero-Anchored Bar Chart & Box Plots):** Sunday meals average higher bills (`$21.41`) and tips (`$3.26`) than Thursday (`$17.68` bill, `$2.77` tip), and Dinner bills (`$20.80`) consistently exceed Lunch (`$17.17`).
3. **`03_bill_vs_tip_scatter.png` (Scatter Plots + Regression Lines):** Higher total bills strongly predict larger dollar tips (`r = 0.676`), whereas tip percentage stays near `15.5%` across bill sizes with outliers concentrated on small bills.
4. **`04_correlation_heatmap.png` (Correlation Matrix Heatmap):** `total_bill` and `tip` share the strongest positive correlation (`r = 0.676`), followed by `total_bill` and `size`, while `tip_pct` shows weak negative correlation with `total_bill`.
5. **`05_tips_dashboard_2x2.png` (2×2 Executive Dashboard at 150 DPI):** Combining the distribution histogram, zero-anchored day bar chart, meal-time scatter plot, and correlation heatmap provides a cohesive single-view visual story.

## Summary by Day of Week
| day | meals | mean_bill | median_bill | mean_tip | median_tip | mean_tip_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Thur | 62 | 17.68 | 16.2 | 2.77 | 2.3 | 16.13 |
| Fri | 19 | 17.15 | 15.38 | 2.73 | 3.0 | 16.99 |
| Sat | 87 | 20.44 | 18.24 | 2.99 | 2.75 | 15.31 |
| Sun | 76 | 21.41 | 19.63 | 3.26 | 3.15 | 16.69 |

## Summary by Meal Time
| time | meals | mean_bill | median_bill | mean_tip | mean_tip_pct |
| --- | --- | --- | --- | --- | --- |
| Lunch | 68 | 17.17 | 15.96 | 2.73 | 16.41 |
| Dinner | 176 | 20.8 | 18.39 | 3.1 | 15.95 |

## Pearson Correlation Matrix
| index | total_bill | tip | size | tip_pct | bill_per_person |
| --- | --- | --- | --- | --- | --- |
| total_bill | 1.0 | 0.676 | 0.598 | -0.339 | 0.648 |
| tip | 0.676 | 1.0 | 0.489 | 0.342 | 0.347 |
| size | 0.598 | 0.489 | 1.0 | -0.143 | -0.175 |
| tip_pct | -0.339 | 0.342 | -0.143 | 1.0 | -0.314 |
| bill_per_person | 0.648 | 0.347 | -0.175 | -0.314 | 1.0 |
