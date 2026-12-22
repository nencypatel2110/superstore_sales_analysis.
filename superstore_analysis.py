# Superstore Sales Analysis - SAM AI Technologies Internship (Task 2)
# Works as a normal script (python superstore_analysis.py) or cell-by-cell in
# VS Code / Jupyter (each "# %%" line starts a new cell).

# %% 1. Import libraries
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")
Path("outputs").mkdir(exist_ok=True)


def money(x):
    return f"${x:,.0f}"


# %% 2. Load the dataset
# Put the Superstore file inside the data/ folder. Accepted: .csv, .xls, .xlsx
# (the Tableau file is "Sample - Superstore.xls", the data is in the "Orders" sheet)
def find_data_file():
    files = [
        p for p in Path("data").glob("*")
        if p.suffix.lower() in (".csv", ".xls", ".xlsx") and "superstore" in p.name.lower()
    ]
    if not files:
        raise FileNotFoundError(
            "No Superstore file found in the data/ folder. "
            "Save it as e.g. data/Sample - Superstore.xls (or .csv)."
        )
    return files[0]


path = find_data_file()
print("Loading:", path)

if path.suffix.lower() == ".csv":
    try:
        df = pd.read_csv(path)
    except UnicodeDecodeError:  # the Kaggle CSV version uses Windows encoding
        df = pd.read_csv(path, encoding="latin-1")
else:
    try:
        df = pd.read_excel(path, sheet_name="Orders")
    except ValueError:  # sheet not named "Orders" -> use the first sheet
        df = pd.read_excel(path)

print("Shape:", df.shape)
print(df.head())
print(df.info())

# %% 3. Data cleaning
df.columns = df.columns.str.strip()
print("Missing values:\n", df.isnull().sum())
print("Duplicate rows:", df.duplicated().sum())

df = df.drop_duplicates()
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df = df.dropna(subset=["Order Date", "Sales", "Profit"])

df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()

print(f"Date range: {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")
print(f"Total Sales : {money(df['Sales'].sum())}")
print(f"Total Profit: {money(df['Profit'].sum())}")

# %% 4. Objective 1 - Total sales and profit by product category
category = (
    df.groupby("Category")[["Sales", "Profit"]].sum().round(2)
    .sort_values("Sales", ascending=False)
)
category["Profit Margin %"] = (category["Profit"] / category["Sales"] * 100).round(2)
print(category)
category.to_csv("outputs/category_summary.csv")

sub_category = (
    df.groupby("Sub-Category")[["Sales", "Profit"]].sum().round(2)
    .sort_values("Profit", ascending=False)
)
print(sub_category)
sub_category.to_csv("outputs/subcategory_summary.csv")

# %% 5. Objective 2 - Top 10 best-selling products
top_products = (
    df.groupby("Product Name")["Sales"].sum().sort_values(ascending=False).head(10).round(2)
)
print(top_products)
top_products.to_csv("outputs/top10_products_by_sales.csv")

# Bonus: top 10 by quantity sold
top_products_qty = (
    df.groupby("Product Name")["Quantity"].sum().sort_values(ascending=False).head(10)
)
print(top_products_qty)

# %% 6. Objective 3 - Sales performance across regions
region = df.groupby("Region").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
).round(2).sort_values("Sales", ascending=False)
region["Profit Margin %"] = (region["Profit"] / region["Sales"] * 100).round(2)
print(region)
region.to_csv("outputs/region_summary.csv")

# %% 7. Objective 4 - Monthly sales and profit trends
monthly = df.groupby("Month")[["Sales", "Profit"]].sum().round(2)
print(monthly.head(12))
monthly.to_csv("outputs/monthly_summary.csv")

# %% 8. Chart 1 - Sales & profit by category
cat_plot = category.reset_index().melt(
    id_vars="Category", value_vars=["Sales", "Profit"], var_name="Metric", value_name="Amount"
)
plt.figure(figsize=(9, 6))
ax = sns.barplot(data=cat_plot, x="Category", y="Amount", hue="Metric",
                 palette={"Sales": "#1f77b4", "Profit": "#2ca02c"})
for container in ax.containers:
    ax.bar_label(container, labels=[money(v) for v in container.datavalues], fontsize=9)
plt.title("Total Sales and Profit by Product Category")
plt.ylabel("Amount ($)")
plt.tight_layout()
plt.savefig("outputs/01_category_sales_profit.png", dpi=150)
plt.show()

# %% 9. Chart 2 - Top 10 best-selling products
labels = [n if len(n) <= 45 else n[:42] + "..." for n in top_products.index]
plt.figure(figsize=(11, 6))
sns.barplot(x=top_products.values, y=labels, hue=labels, palette="Blues_r", legend=False)
plt.title("Top 10 Best-Selling Products (by Sales)")
plt.xlabel("Total Sales ($)")
plt.ylabel("")
plt.tight_layout()
plt.savefig("outputs/02_top10_products.png", dpi=150)
plt.show()

# %% 10. Chart 3 - Region comparison (bar + pie)
fig, axes = plt.subplots(1, 2, figsize=(13, 6))

reg_plot = region.reset_index().melt(
    id_vars="Region", value_vars=["Sales", "Profit"], var_name="Metric", value_name="Amount"
)
sns.barplot(data=reg_plot, x="Region", y="Amount", hue="Metric",
            palette={"Sales": "#1f77b4", "Profit": "#2ca02c"}, ax=axes[0])
axes[0].set_title("Sales and Profit by Region")
axes[0].set_ylabel("Amount ($)")

axes[1].pie(region["Sales"], labels=region.index, autopct="%1.1f%%", startangle=90)
axes[1].set_title("Share of Total Sales by Region")

plt.tight_layout()
plt.savefig("outputs/03_region_comparison.png", dpi=150)
plt.show()

# %% 11. Chart 4 - Monthly sales and profit trends
fig, axes = plt.subplots(2, 1, figsize=(13, 9), sharex=True)

axes[0].plot(monthly.index, monthly["Sales"], marker="o", color="#1f77b4")
axes[0].set_title("Monthly Sales Trend")
axes[0].set_ylabel("Sales ($)")

axes[1].plot(monthly.index, monthly["Profit"], marker="o", color="#2ca02c")
axes[1].axhline(0, color="red", linewidth=0.8, linestyle="--")
axes[1].set_title("Monthly Profit Trend")
axes[1].set_ylabel("Profit ($)")
axes[1].set_xlabel("Month")

plt.tight_layout()
plt.savefig("outputs/04_monthly_trends.png", dpi=150)
plt.show()

# %% 12. Bonus chart - Profit by sub-category (red = loss-making)
sc = sub_category.sort_values("Profit")
colors = ["#d62728" if v < 0 else "#2ca02c" for v in sc["Profit"]]
plt.figure(figsize=(10, 8))
plt.barh(sc.index, sc["Profit"], color=colors)
plt.axvline(0, color="black", linewidth=0.8)
plt.title("Profit by Sub-Category")
plt.xlabel("Profit ($)")
plt.tight_layout()
plt.savefig("outputs/05_subcategory_profit.png", dpi=150)
plt.show()

# %% 13. Bonus chart - Yearly sales and profit
yearly = df.groupby("Year")[["Sales", "Profit"]].sum()
yearly.plot(kind="bar", figsize=(9, 6), color=["#1f77b4", "#2ca02c"])
plt.title("Yearly Sales and Profit")
plt.ylabel("Amount ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("outputs/06_yearly_sales_profit.png", dpi=150)
plt.show()

# %% 14. Key insights (copy into your README / LinkedIn post)
loss_makers = sub_category[sub_category["Profit"] < 0].index.tolist()
best_month = monthly["Sales"].idxmax()

print("\n===== KEY INSIGHTS =====")
print(f"1. Total sales {money(df['Sales'].sum())}, total profit {money(df['Profit'].sum())} "
      f"({df['Profit'].sum() / df['Sales'].sum():.1%} margin)")
print(f"2. Highest-selling category: {category.index[0]} ({money(category['Sales'].iloc[0])})")
print(f"3. Most profitable category: {category['Profit'].idxmax()}")
print(f"4. Best-selling product: {top_products.index[0]} ({money(top_products.iloc[0])})")
print(f"5. Top region by sales: {region.index[0]} ({money(region['Sales'].iloc[0])})")
print(f"6. Best month for sales: {best_month:%B %Y} ({money(monthly['Sales'].max())})")
print(f"7. Loss-making sub-categories: {loss_makers if loss_makers else 'None'}")
