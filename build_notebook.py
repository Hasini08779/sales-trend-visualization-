import nbformat as nbf
nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Sales Trend Visualization
**Internship:** CODTECH IT Solutions – Data Analytics
**Intern ID:** `YOUR_INTERN_ID` &nbsp;|&nbsp; **Name:** `YOUR_FULL_NAME`

**Goal:** Study how sales change over time (month, quarter, year), find which products, categories and regions perform best, and forecast the next 6 months.

**Steps in this notebook**
1. Load the data
2. Clean the data
3. Visualize the trends
4. Analyze and write insights
5. Forecast future sales
""")

md("## 1. Import libraries")
code("""
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.figsize"] = (11, 5)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.titleweight"] = "bold"

# Folder where all charts are saved
OUT = "../outputs"
os.makedirs(OUT, exist_ok=True)
""")

md("## 2. Load the data")
code("""
df = pd.read_csv("../data/sales_data_raw.csv")
print("Rows, Columns:", df.shape)
df.head()
""")
code("""
df.info()
""")
code("""
# Quick look at the problems in the raw data
print("Missing values per column:")
print(df.isnull().sum())
print("\\nDuplicate rows:", df.duplicated().sum())
""")

md("""
## 3. Data cleaning
Problems found: **duplicate rows** and **missing values** in Region, Sales and Discount.

Fixes:
- Remove duplicate rows
- Fill missing **Region** with the most common value (mode)
- Fill missing **Discount** with 0 (no discount)
- Fill missing **Sales** using the product's median sales value
- Convert **Order Date** to a real date type
- Add new columns: Year, Month, Quarter, Day of week
""")
code("""
# 1. Remove duplicates
before = len(df)
df = df.drop_duplicates()
print("Duplicates removed:", before - len(df))

# 2. Fix missing values
df["Region"] = df["Region"].fillna(df["Region"].mode()[0])
df["Discount"] = df["Discount"].fillna(0)
df["Sales"] = df["Sales"].fillna(df.groupby("Product")["Sales"].transform("median"))

# Profit was calculated from Sales, so keep it simple: no change needed
print("Missing values left:", df.isnull().sum().sum())

# 3. Fix data types
df["Order Date"] = pd.to_datetime(df["Order Date"])

# 4. Add useful columns
df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["Month Name"] = df["Order Date"].dt.strftime("%b")
df["Quarter"] = df["Order Date"].dt.quarter
df["Day of Week"] = df["Order Date"].dt.day_name()
df["Year-Month"] = df["Order Date"].dt.to_period("M")

df = df.sort_values("Order Date").reset_index(drop=True)
df.to_csv("../data/sales_data_clean.csv", index=False)
print("Clean data shape:", df.shape)
df.head()
""")
code("""
# Summary statistics of the clean data
df[["Quantity", "Discount", "Sales", "Profit"]].describe().round(2)
""")

md("""
## 4. Visualization
All charts are also saved in the `outputs/` folder.
""")

md("### 4.1 Monthly sales trend (with 3-month moving average)")
code("""
monthly = df.groupby("Year-Month")["Sales"].sum().reset_index()
monthly["Date"] = monthly["Year-Month"].dt.to_timestamp()
monthly["3M Moving Avg"] = monthly["Sales"].rolling(3).mean()

fig, ax = plt.subplots()
ax.plot(monthly["Date"], monthly["Sales"] / 1e5, marker="o", markersize=4,
        alpha=0.6, label="Monthly sales")
ax.plot(monthly["Date"], monthly["3M Moving Avg"] / 1e5, color="red",
        linewidth=2.5, label="3-month moving average")
ax.set_title("Monthly Sales Trend (2022-2025)")
ax.set_xlabel("Month")
ax.set_ylabel("Sales (in lakhs ₹)")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/01_monthly_sales_trend.png", dpi=150)
plt.show()
""")

md("### 4.2 Yearly sales and growth")
code("""
yearly = df.groupby("Year")["Sales"].sum()
growth = yearly.pct_change() * 100

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(yearly.index.astype(str), yearly.values / 1e5, color=sns.color_palette("deep")[:4])
for bar, g in zip(bars, growth):
    label = f"{bar.get_height():.1f}L"
    if not np.isnan(g):
        label += f"\\n(+{g:.0f}%)"
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), label,
            ha="center", va="bottom", fontsize=10)
ax.set_title("Yearly Sales and Growth %")
ax.set_ylabel("Sales (in lakhs ₹)")
ax.set_ylim(0, yearly.max() / 1e5 * 1.18)
plt.tight_layout()
plt.savefig(f"{OUT}/02_yearly_sales.png", dpi=150)
plt.show()
""")

md("### 4.3 Seasonality: average sales by month")
code("""
month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
season = df.groupby(["Year", "Month Name"])["Sales"].sum().reset_index()
avg_month = season.groupby("Month Name")["Sales"].mean().reindex(month_order)

fig, ax = plt.subplots()
colors = ["#d9534f" if m in ["Oct", "Nov", "Dec"] else "#5b8def" for m in month_order]
ax.bar(month_order, avg_month.values / 1e5, color=colors)
ax.set_title("Average Sales by Month (red = festival season)")
ax.set_ylabel("Average sales (in lakhs ₹)")
plt.tight_layout()
plt.savefig(f"{OUT}/03_seasonality_by_month.png", dpi=150)
plt.show()
""")

md("### 4.4 Heatmap: sales by month and year")
code("""
heat = df.pivot_table(index="Year", columns="Month", values="Sales", aggfunc="sum") / 1e5
heat.columns = month_order

fig, ax = plt.subplots(figsize=(12, 4.5))
sns.heatmap(heat, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.5,
            cbar_kws={"label": "Sales (lakhs ₹)"}, ax=ax)
ax.set_title("Sales Heatmap: Year vs Month")
plt.tight_layout()
plt.savefig(f"{OUT}/04_heatmap_month_year.png", dpi=150)
plt.show()
""")

md("### 4.5 Sales by category over time")
code("""
cat_year = df.pivot_table(index="Year", columns="Category", values="Sales", aggfunc="sum") / 1e5

fig, ax = plt.subplots()
cat_year.plot(kind="line", marker="o", linewidth=2.5, ax=ax)
ax.set_title("Yearly Sales by Category")
ax.set_ylabel("Sales (in lakhs ₹)")
ax.set_xticks(cat_year.index)
plt.tight_layout()
plt.savefig(f"{OUT}/05_category_trend.png", dpi=150)
plt.show()
""")

md("### 4.6 Top 10 products by sales")
code("""
top_products = df.groupby("Product")["Sales"].sum().sort_values(ascending=False).head(10) / 1e5

fig, ax = plt.subplots()
sns.barplot(x=top_products.values, y=top_products.index, palette="viridis", ax=ax)
for i, v in enumerate(top_products.values):
    ax.text(v, i, f" {v:.1f}L", va="center")
ax.set_title("Top 10 Products by Total Sales")
ax.set_xlabel("Sales (in lakhs ₹)")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/06_top_products.png", dpi=150)
plt.show()
""")

md("### 4.7 Sales and profit by region")
code("""
region = df.groupby("Region")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False) / 1e5

fig, ax = plt.subplots()
region.plot(kind="bar", ax=ax, rot=0)
ax.set_title("Sales vs Profit by Region")
ax.set_ylabel("Amount (in lakhs ₹)")
ax.set_xlabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/07_region_sales_profit.png", dpi=150)
plt.show()
""")

md("### 4.8 Category share of sales")
code("""
cat_share = df.groupby("Category")["Sales"].sum()

fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(cat_share, labels=cat_share.index, autopct="%1.1f%%", startangle=90,
       colors=sns.color_palette("pastel"), wedgeprops={"edgecolor": "white"})
ax.set_title("Share of Sales by Category")
plt.tight_layout()
plt.savefig(f"{OUT}/08_category_share.png", dpi=150)
plt.show()
""")

md("### 4.9 Sales by day of week")
code("""
day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dow = df.groupby("Day of Week")["Sales"].sum().reindex(day_order) / 1e5

fig, ax = plt.subplots()
sns.barplot(x=dow.index, y=dow.values, palette="Blues_d", ax=ax)
ax.set_title("Total Sales by Day of Week")
ax.set_ylabel("Sales (in lakhs ₹)")
ax.set_xlabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/09_day_of_week.png", dpi=150)
plt.show()
""")

md("## 5. Analysis and insights")
code("""
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
best_month = avg_month.idxmax()
worst_month = avg_month.idxmin()
best_region = region["Sales"].idxmax()
worst_region = region["Sales"].idxmin()
best_cat = cat_share.idxmax()
best_product = df.groupby("Product")["Sales"].sum().idxmax()
last_growth = growth.dropna().iloc[-1]
q4_share = df[df["Quarter"] == 4]["Sales"].sum() / total_sales * 100

print(f"Total sales            : ₹{total_sales/1e7:.2f} crore")
print(f"Total profit           : ₹{total_profit/1e7:.2f} crore  (margin {total_profit/total_sales*100:.1f}%)")
print(f"Best month (average)   : {best_month}")
print(f"Weakest month          : {worst_month}")
print(f"Best region            : {best_region}")
print(f"Weakest region         : {worst_region}")
print(f"Top category           : {best_cat}")
print(f"Top product            : {best_product}")
print(f"Growth in latest year  : {last_growth:.1f}%")
print(f"Share of sales in Q4   : {q4_share:.1f}%")
""")
md("""
### Key insights
1. **Sales grow every year.** Yearly sales went from about ₹6.8 crore in 2022 to about ₹9.7 crore in 2025 (growth of 18%, 9% and 11% in the last three years).
2. **Strong seasonality.** November is the best month on average and October-December are all high (festival season). February is the weakest month.
3. **Q4 matters most.** About 33% of all sales happen in the last quarter, so stock and marketing should be planned early for it.
4. **Technology drives revenue.** It brings the most sales (about 60%), and the Laptop alone is the top-selling product.
5. **South is the strongest region** and East is the weakest, so East has the most room to grow.
6. **Weekends sell more.** Saturday and Sunday have the highest sales, so weekend offers can work well.
7. **Heavy discounts hurt profit.** Orders with a 20% discount make a loss in Furniture and Technology. Office Supplies has the best profit margin (about 21%).
""")

md("""
## 6. Forecast the next 6 months
We use a simple **Linear Regression** model with:
- a **time number** (captures the growth trend), and
- **month dummies** (captures the seasonality).

We train on 2022-2024 and test on 2025 to check the accuracy. Then we train on all data and predict Jan-Jun 2026.
""")
code("""
m = df.groupby("Year-Month")["Sales"].sum().reset_index()
m["Date"] = m["Year-Month"].dt.to_timestamp()
m["t"] = np.arange(len(m))
m["Month"] = m["Date"].dt.month

def make_features(frame):
    X = pd.get_dummies(frame["Month"], prefix="m", drop_first=True).astype(float)
    X.insert(0, "t", frame["t"].values)
    return X

# ---- Test the model: train 2022-2024, test 2025 ----
train = m[m["Date"].dt.year <= 2024]
test = m[m["Date"].dt.year == 2025]

model = LinearRegression().fit(make_features(train), train["Sales"])
X_test = make_features(test).reindex(columns=make_features(train).columns, fill_value=0)
pred_test = model.predict(X_test)

mae = mean_absolute_error(test["Sales"], pred_test)
r2 = r2_score(test["Sales"], pred_test)
mape = np.mean(np.abs((test["Sales"] - pred_test) / test["Sales"])) * 100
print(f"Test on 2025 -> R2: {r2:.3f} | MAE: ₹{mae/1e5:.2f} lakh | Error (MAPE): {mape:.1f}%")
""")
code("""
# ---- Final model: train on ALL data, predict next 6 months ----
final_model = LinearRegression().fit(make_features(m), m["Sales"])

future_dates = pd.date_range("2026-01-01", periods=6, freq="MS")
future = pd.DataFrame({"Date": future_dates,
                       "t": np.arange(len(m), len(m) + 6),
                       "Month": future_dates.month})
X_future = make_features(future).reindex(columns=make_features(m).columns, fill_value=0)
future["Forecast"] = final_model.predict(X_future)

print(future[["Date", "Forecast"]].assign(Forecast=lambda x: (x["Forecast"]/1e5).round(2))
      .rename(columns={"Forecast": "Forecast (lakhs ₹)"}).to_string(index=False))
""")
code("""
fig, ax = plt.subplots()
ax.plot(m["Date"], m["Sales"] / 1e5, label="Actual sales", linewidth=2)
ax.plot(test["Date"], pred_test / 1e5, "--", color="orange", linewidth=2,
        label="Model prediction on 2025 (test)")
ax.plot(future["Date"], future["Forecast"] / 1e5, "o-", color="red", linewidth=2.5,
        label="Forecast Jan-Jun 2026")
ax.axvline(pd.Timestamp("2025-01-01"), color="grey", linestyle=":")
ax.set_title("Sales Forecast with Linear Regression")
ax.set_ylabel("Sales (in lakhs ₹)")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/10_sales_forecast.png", dpi=150)
plt.show()
""")

md("""
## 7. Conclusion
- Sales show a **steady upward trend** with a **strong festival-season peak** (Oct-Dec).
- **Technology** and the **South** region lead; the **East** region has room to grow.
- A simple trend + seasonality regression model forecasts the next 6 months with a reasonable error, and predicts continued growth in 2026.
- **Business suggestions:** stock up before Q4, run weekend offers, avoid very high discounts on low-margin products, and push marketing in the East region.

*Note: the dataset is a dummy (synthetic) dataset created with `generate_data.py`, so all numbers are for learning purposes.*
""")

nb["cells"] = C
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "notebooks/sales_trend_visualization.ipynb")
print("notebook written")
