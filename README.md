# Sales Trend Visualization

**Intern ID:** CIS1306
**Full Name:** Darsi Hasini
**No. of Weeks:** 4 Weeks
**Project Name:** Sales Trend Visualization
**Internship:** CODTECH IT Solutions, Data Analytics

---

## Project Scope

In this project I studied how a retail business's sales change over time. I wanted to find out which months sell the most, which products, categories and regions do best, and what sales might look like in the next six months.

The work covers the full analytics flow: cleaning the data, making charts, finding insights, building a simple prediction model, and putting everything in an interactive dashboard.

## Dataset

I used a dummy (made-up) retail sales dataset, created with `generate_data.py`. It has about 19,000 orders from January 2022 to December 2025.

Columns: Order ID, Order Date, Category, Product, Region, Quantity, Discount, Sales, Profit.

The raw file has some duplicate rows and missing values on purpose, so that I could practise data cleaning. The same notebook can also be used with any public sales CSV file, for example the Superstore dataset on Kaggle.

## What I did

1. **Data cleaning:** removed 189 duplicate rows, filled missing values in Region, Discount and Sales, changed the date column to a proper date type, and added Year, Month, Quarter and Day of Week columns.
2. **Visualization:** made 9 charts, including the monthly trend with a moving average, yearly growth, seasonality, a month-year heatmap, top products, and sales by region and category.
3. **Analysis:** wrote down 7 findings from the charts (listed below).
4. **Prediction:** built a Linear Regression model that uses the time trend and the month of the year. I trained it on 2022-2024 and tested it on 2025 (R² = 0.89, average error about 5.8%). Then I used it to forecast January to June 2026.
5. **Dashboard:** built a Streamlit dashboard with filters for year, region and category.

## What I found

- Sales go up every year, from about ₹6.8 crore in 2022 to about ₹9.7 crore in 2025.
- October, November and December are the strongest months, and about one third of yearly sales come in the last quarter. February is the weakest month.
- Technology brings in about 60% of all sales, and the Laptop is the best-selling product.
- The South region sells the most and the East region sells the least.
- Saturday and Sunday have higher sales than weekdays.
- Orders with a 20% discount make a loss in Furniture and Technology.
- The forecast expects sales to keep growing in 2026.

## Output images

![Monthly sales trend](outputs/01_monthly_sales_trend.png)
![Yearly sales](outputs/02_yearly_sales.png)
![Heatmap](outputs/04_heatmap_month_year.png)
![Forecast](outputs/10_sales_forecast.png)

All charts are saved in the `outputs` folder. The dashboard screenshots are also in that folder.

## Folder structure

```
sales-trend-visualization/
├── data/            raw and cleaned dataset
├── notebooks/       main analysis notebook
├── dashboard/       Streamlit dashboard (app.py)
├── outputs/         charts and screenshots
├── docs/            documentation
├── generate_data.py code that creates the dummy dataset
├── requirements.txt
└── README.md
```

## How to run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/sales_trend_visualization.ipynb
python3 -m streamlit run dashboard/app.py
```

Run the dashboard command from the main project folder.

## Tools used

Python, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, Plotly, Streamlit, Jupyter Notebook.

## Note

The data is dummy data created for learning, so the numbers are not from a real business.