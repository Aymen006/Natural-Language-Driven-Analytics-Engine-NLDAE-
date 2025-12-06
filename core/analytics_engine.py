import os
import pandas as pd

DATA_DIR = "./generated_tables"

# ============= LOAD TABLES ============= #

def load_tables():
    print("\n▶️ Starting: load_tables()")

    sale_orders = pd.read_csv(os.path.join(DATA_DIR, "sale_orders.csv"), parse_dates=["order_date"])
    sale_order_lines = pd.read_csv(os.path.join(DATA_DIR, "sale_order_lines.csv"))
    products = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
    customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"), parse_dates=["first_purchase", "last_purchase"])
    stores = pd.read_csv(os.path.join(DATA_DIR, "stores.csv"))

    print("   ✔ Tables loaded successfully")
    print("✅ Done: load_tables()\n")

    return {
        "orders": sale_orders,
        "order_lines": sale_order_lines,
        "products": products,
        "customers": customers,
        "stores": stores,
    }


# ============= BASIC METRICS ============= #

def total_sales():
    print("\n▶️ Starting: total_sales()")
    tables = load_tables()
    orders = tables["orders"]
    result = orders["total_cost"].sum()
    print(f"   ✔ Total sales = {result}")
    print("✅ Done: total_sales()\n")
    return result


def total_profit():
    print("\n▶️ Starting: total_profit()")
    tables = load_tables()
    orders = tables["orders"]
    result = orders["order_profit"].sum()
    print(f"   ✔ Total profit = {result}")
    print("✅ Done: total_profit()\n")
    return result


def average_order_value():
    print("\n▶️ Starting: average_order_value()")
    tables = load_tables()
    orders = tables["orders"]
    result = orders["total_cost"].mean()
    print(f"   ✔ AOV = {result}")
    print("✅ Done: average_order_value()\n")
    return result


def sales_over_time(freq="M"):
    print(f"\n▶️ Starting: sales_over_time(freq='{freq}')")
    tables = load_tables()
    orders = tables["orders"]
    ts = orders.set_index("order_date")["total_cost"].resample(freq).sum()
    print("   ✔ Computed sales over time")
    print("✅ Done: sales_over_time()\n")
    return ts.reset_index(name="total_sales")


def profit_over_time(freq="M"):
    print(f"\n▶️ Starting: profit_over_time(freq='{freq}')")
    tables = load_tables()
    orders = tables["orders"]
    ts = orders.set_index("order_date")["order_profit"].resample(freq).sum()
    print("   ✔ Computed profit over time")
    print("✅ Done: profit_over_time()\n")
    return ts.reset_index(name="total_profit")


def sales_growth_over_time(freq="M"):
    print(f"\n▶️ Starting: sales_growth_over_time(freq='{freq}')")
    df = sales_over_time(freq)
    df["growth_rate"] = df["total_sales"].pct_change()
    print("   ✔ Computed sales growth rate")
    print("✅ Done: sales_growth_over_time()\n")
    return df


# ============= PRODUCT & CATEGORY ============= #

def sales_by_product(top_n=20):
    print(f"\n▶️ Starting: sales_by_product(top_n={top_n})")
    tables = load_tables()
    lines = tables["order_lines"]
    products = tables["products"]

    merged = lines.merge(products, on="product_id", how="left")
    grouped = merged.groupby(["product_id", "product_name"], as_index=False).agg(
        total_quantity=("quantity", "sum"),
        total_revenue=("line_subtotal", "sum"),
        total_margin=("line_margin", "sum")
    )

    print("   ✔ Computed product-level sales")
    print("✅ Done: sales_by_product()\n")
    return grouped.sort_values("total_revenue", ascending=False).head(top_n)


def sales_by_category():
    print("\n▶️ Starting: sales_by_category()")
    tables = load_tables()
    lines = tables["order_lines"]
    products = tables["products"]

    merged = lines.merge(products, on="product_id", how="left")
    grouped = merged.groupby("product_category", as_index=False).agg(
        total_quantity=("quantity", "sum"),
        total_revenue=("line_subtotal", "sum"),
        total_margin=("line_margin", "sum")
    )

    print("   ✔ Computed category-level performance")
    print("✅ Done: sales_by_category()\n")
    return grouped.sort_values("total_revenue", ascending=False)


def category_trend_over_time(freq="M"):
    print(f"\n▶️ Starting: category_trend_over_time(freq='{freq}')")
    tables = load_tables()
    orders = tables["orders"]
    lines = tables["order_lines"]
    products = tables["products"]

    lines = lines.merge(orders[["order_id", "order_date"]], on="order_id", how="left")
    lines = lines.merge(products[["product_id", "product_category"]], on="product_id", how="left")
    lines.set_index("order_date", inplace=True)

    grouped = lines.groupby([pd.Grouper(freq=freq), "product_category"])["line_subtotal"].sum().reset_index()
    grouped = grouped.rename(columns={"line_subtotal": "total_revenue"})

    print("   ✔ Computed category trends")
    print("✅ Done: category_trend_over_time()\n")
    return grouped


# ============= STORE PERFORMANCE ============= #

def sales_by_store():
    print("\n▶️ Starting: sales_by_store()")
    tables = load_tables()
    orders = tables["orders"]
    stores = tables["stores"]

    merged = orders.merge(stores, on="store_id", how="left")
    grouped = merged.groupby(["store_id", "city", "store_type", "region"], as_index=False).agg(
        total_revenue=("total_cost", "sum"),
        total_profit=("order_profit", "sum"),
        avg_basket_size=("basket_size", "mean")
    )

    print("   ✔ Computed store-level performance")
    print("✅ Done: sales_by_store()\n")
    return grouped.sort_values("total_revenue", ascending=False)


def sales_by_region():
    print("\n▶️ Starting: sales_by_region()")
    tables = load_tables()
    orders = tables["orders"]
    stores = tables["stores"]

    merged = orders.merge(stores[["store_id", "region"]], on="store_id", how="left")
    grouped = merged.groupby("region", as_index=False).agg(
        total_revenue=("total_cost", "sum"),
        total_profit=("order_profit", "sum")
    )

    print("   ✔ Computed region-level performance")
    print("✅ Done: sales_by_region()\n")
    return grouped.sort_values("total_revenue", ascending=False)


# ============= CUSTOMER ANALYTICS ============= #

def customer_rfm():
    print("\n▶️ Starting: customer_rfm()")
    tables = load_tables()
    customers = tables["customers"]

    today = customers["last_purchase"].max()

    customers["recency_days"] = (today - customers["last_purchase"]).dt.days
    customers["frequency"] = customers["total_orders"]
    customers["monetary"] = customers["total_spent"]

    print("   ✔ Computed RFM metrics")
    print("✅ Done: customer_rfm()\n")
    return customers[[
        "customer_id", "customer_name", "city", "region",
        "recency_days", "frequency", "monetary"
    ]]


def customer_segments_by_spend():
    print("\n▶️ Starting: customer_segments_by_spend()")
    tables = load_tables()
    customers = tables["customers"]

    bins = (0, 100, 500, 1000, 5000, 1e9)
    labels = ["Very Low", "Low", "Medium", "High", "VIP"]

    customers["spend_segment"] = pd.cut(customers["total_spent"], bins=bins, labels=labels, right=False)

    grouped = customers.groupby("spend_segment", as_index=False).agg(
        customers=("customer_id", "nunique"),
        total_revenue=("total_spent", "sum")
    )

    print("   ✔ Computed spend segments")
    print("✅ Done: customer_segments_by_spend()\n")
    return grouped


def repeat_vs_new_customers():
    print("\n▶️ Starting: repeat_vs_new_customers()")
    tables = load_tables()
    orders = tables["orders"]

    counts = orders.groupby("customer_id")["order_id"].count()

    new_customers = (counts == 1).sum()
    repeat_customers = (counts > 1).sum()

    result = {
        "new_customers": int(new_customers),
        "repeat_customers": int(repeat_customers),
        "percent_new": float(new_customers / len(counts) * 100.0),
        "percent_repeat": float(repeat_customers / len(counts) * 100.0),
    }

    print("   ✔ Computed new vs repeat customers")
    print("✅ Done: repeat_vs_new_customers()\n")
    return result


# ============= HIGH LEVEL SUMMARY ============= #

def compute_business_summary():
    print("\n▶️ Starting: compute_business_summary()")
    tables = load_tables()
    orders = tables["orders"]
    products = tables["products"]
    customers = tables["customers"]
    stores = tables["stores"]

    summary = {
        "total_sales": float(orders["total_cost"].sum()),
        "total_profit": float(orders["order_profit"].sum()),
        "average_order_value": float(orders["total_cost"].mean()),
        "num_orders": int(len(orders)),
        "num_customers": int(len(customers)),
        "num_products": int(len(products)),
        "num_stores": int(len(stores)),
    }

    print("   ✔ Computed business summary")
    print("✅ Done: compute_business_summary()\n")

    return summary
