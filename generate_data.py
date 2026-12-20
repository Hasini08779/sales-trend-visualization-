"""
generate_data.py
Creates a dummy (synthetic) retail sales dataset for the project.
The data has a yearly growth trend + seasonality (festival/holiday peaks),
and a few deliberate problems (duplicates, missing values) so that
the data cleaning step has something real to fix.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# ---- Master lists -------------------------------------------------------
products = {
    "Technology":      {"Laptop": 55000, "Smartphone": 22000, "Headphones": 2500,
                        "Tablet": 18000, "Smartwatch": 6000},
    "Furniture":       {"Office Chair": 7000, "Study Table": 6500, "Bookshelf": 4500,
                        "Sofa": 25000, "Bed": 20000},
    "Office Supplies": {"Notebook Pack": 300, "Printer": 9000, "Pen Box": 250,
                        "File Folder": 400, "Stapler": 200},
}
regions = {"South": 0.32, "West": 0.26, "North": 0.24, "East": 0.18}
# Month weights: peaks in Oct-Dec (festival season), small bump in Mar
month_w = {1: 0.85, 2: 0.80, 3: 1.00, 4: 0.90, 5: 0.90, 6: 0.88,
           7: 0.92, 8: 0.95, 9: 1.00, 10: 1.30, 11: 1.45, 12: 1.35}

rows = []
dates = pd.date_range("2022-01-01", "2025-12-31", freq="D")
order_id = 1000
for d in dates:
    year_growth = 1 + 0.15 * (d.year - 2022)        # ~15% growth per year
    n_orders = rng.poisson(10 * month_w[d.month] * year_growth * (1.15 if d.dayofweek >= 5 else 1))
    for _ in range(n_orders):
        cat = rng.choice(list(products), p=[0.35, 0.30, 0.35])
        prod = rng.choice(list(products[cat]))
        base = products[cat][prod]
        qty = int(rng.integers(1, 5 if cat == "Office Supplies" else 3))
        discount = float(rng.choice([0, 0.05, 0.10, 0.20], p=[0.5, 0.2, 0.2, 0.1]))
        sales = round(base * qty * (1 - discount) * rng.uniform(0.95, 1.05), 2)
        margin = {"Technology": 0.15, "Furniture": 0.10, "Office Supplies": 0.25}[cat]
        profit = round(sales * (margin - discount * 0.8) , 2)
        region = rng.choice(list(regions), p=list(regions.values()))
        order_id += 1
        rows.append([f"ORD-{order_id}", d.strftime("%Y-%m-%d"), cat, prod, region,
                     qty, discount, sales, profit])

df = pd.DataFrame(rows, columns=["Order ID", "Order Date", "Category", "Product",
                                 "Region", "Quantity", "Discount", "Sales", "Profit"])

# ---- Add deliberate dirty data -----------------------------------------
dup = df.sample(frac=0.01, random_state=1)
df = pd.concat([df, dup], ignore_index=True)                       # duplicates
for col, frac in [("Region", 0.01), ("Sales", 0.005), ("Discount", 0.01)]:
    idx = df.sample(frac=frac, random_state=len(col) * 11).index
    df.loc[idx, col] = np.nan                                      # missing values
df = df.sample(frac=1, random_state=7).reset_index(drop=True)      # shuffle

df.to_csv("data/sales_data_raw.csv", index=False)
print("Raw dataset saved:", df.shape)
