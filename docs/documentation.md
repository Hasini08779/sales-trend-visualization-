# Documentation: Sales Trend Visualization

## 1. Objective
Understand how sales change over time and which products, categories and regions drive them, then forecast the next 6 months.

## 2. Data
- File: `data/sales_data_raw.csv` (19,415 rows before cleaning), created by `generate_data.py`.
- Columns: Order ID, Order Date, Category, Product, Region, Quantity, Discount, Sales, Profit.
- Cleaned file: `data/sales_data_clean.csv` (19,226 rows, 15 columns).

## 3. Cleaning steps
| Problem | Fix |
|---|---|
| 189 duplicate rows | Removed with `drop_duplicates()` |
| Missing Region | Filled with the most common region |
| Missing Discount | Filled with 0 |
| Missing Sales | Filled with the median Sales of the same product |
| Order Date stored as text | Converted to datetime |
| No time columns | Added Year, Month, Month Name, Quarter, Day of Week, Year-Month |

## 4. Visualizations (in `outputs/`)
1. Monthly sales trend with 3-month moving average
2. Yearly sales and growth %
3. Average sales by month (seasonality)
4. Heatmap of month vs year
5. Yearly sales by category
6. Top 10 products
7. Sales and profit by region
8. Category share (pie)
9. Sales by day of week
10. Forecast chart

## 5. Forecast model
- Model: Linear Regression.
- Features: a time number (for growth trend) and month dummy columns (for seasonality).
- Validation: trained on 2022 to 2024, tested on 2025. Result: R² 0.89, MAE about ₹4.5 lakh, MAPE about 5.8%.
- Final model trained on all data, then predicted Jan to Jun 2026.

## 6. Dashboard
Streamlit app (`dashboard/app.py`) with filters for Year, Region and Category, KPI cards (sales, profit, orders, margin) and four charts.

## 7. Limitations
- The data is synthetic, so real-world numbers will differ.
- Linear Regression is simple. Models like SARIMA or Prophet can improve forecasts.

## 8. Future work
Add more years of real data, try Prophet or SARIMA, and deploy the dashboard online.
