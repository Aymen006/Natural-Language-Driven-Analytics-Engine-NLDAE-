# utils/preprocessing.py

import os
import ast
import random
import pandas as pd
from typing import Dict, Tuple, List, Any
from utils.cleaning_pipeline import clean_transactions

INPUT_CSV = "./data/Retail_Transactions_Dataset.csv"
OUTPUT_DIR = "./generated_tables"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ---------- HELPERS ----------

def load_and_clean() -> pd.DataFrame:
    """Loads the raw dataset and applies the cleaning pipeline."""
    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError(f"Input data not found at {INPUT_CSV}")
    
    df_raw = pd.read_csv(INPUT_CSV)
    df = clean_transactions(df_raw)
    return df


def parse_product_list(x: Any) -> List[str]:
    """
    Product column is a string like "['Apple', 'Milk']".
    Convert it to a Python list: ['Apple', 'Milk'].
    """
    if isinstance(x, list):
        return x
    try:
        return ast.literal_eval(x) if isinstance(x, str) else []
    except Exception:
        return []


def assign_product_category(product_name: str) -> str:
    """
    Heuristic category assignment based on keywords.
    """
    p = product_name.lower()
    if any(k in p for k in ["milk", "yogurt", "cheese"]):
        return "Dairy"
    if any(k in p for k in ["apple", "banana", "orange", "berry", "grape", "fruit"]):
        return "Fruits"
    if any(k in p for k in ["bread", "croissant", "bun", "loaf"]):
        return "Bakery"
    if any(k in p for k in ["chicken", "beef", "pork", "fish", "meat"]):
        return "Meat"
    if any(k in p for k in ["soap", "shampoo", "detergent", "cleaner"]):
        return "Household"
    if any(k in p for k in ["soda", "juice", "water", "tea", "coffee"]):
        return "Beverages"
    return "General"


def split_quantity(total_items: int, num_products: int) -> List[int]:
    """
    Distributes total_items across num_products.
    """
    if num_products <= 0:
        return []

    if total_items < num_products:
        return [1] * num_products

    quantities = [1] * num_products
    remaining = total_items - num_products

    for i in range(num_products):
        if remaining <= 0:
            break
        add = random.randint(0, remaining)
        quantities[i] += add
        remaining -= add

    if remaining > 0:
        quantities[-1] += remaining

    return quantities


# ---------- PRODUCTS TABLE ----------

def generate_products_table(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict, Dict, Dict]:
    """Generates the products dimension table."""
    df_local = df.copy()
    df_local["product_list"] = df_local["product"].apply(parse_product_list)

    all_products = sorted({p for plist in df_local["product_list"] for p in plist})

    unit_prices = [round(random.uniform(3.0, 30.0), 2) for _ in all_products]
    cost_prices = [round(up * random.uniform(0.5, 0.85), 2) for up in unit_prices]
    categories = [assign_product_category(p) for p in all_products]

    products_df = pd.DataFrame({
        "product_id": range(1, len(all_products) + 1),
        "product_name": all_products,
        "product_category": categories,
        "unit_price": unit_prices,
        "cost_price": cost_prices,
    })

    product_to_id = dict(zip(products_df["product_name"], products_df["product_id"]))
    product_to_price = dict(zip(products_df["product_name"], products_df["unit_price"]))
    product_to_cost = dict(zip(products_df["product_name"], products_df["cost_price"]))

    return products_df, product_to_id, product_to_price, product_to_cost


# ---------- STORES TABLE ----------

def generate_stores_table(df: pd.DataFrame) -> pd.DataFrame:
    """Generates the stores dimension table."""
    stores_df = df[["store_id", "city", "store_type", "region"]] \
        .drop_duplicates() \
        .reset_index(drop=True)
    return stores_df


# ---------- PROMOTIONS TABLE ----------

def generate_promotions_table(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
    """Generates the promotions dimension table."""
    promotions = df["promotion"].dropna().unique()
    promotions_df = pd.DataFrame({
        "promotion_id": range(1, len(promotions) + 1),
        "promotion_name": promotions
    })
    promo_map = dict(zip(promotions_df["promotion_name"], promotions_df["promotion_id"]))
    return promotions_df, promo_map


# ---------- ORDER LINES TABLE ----------

def generate_order_lines_table(
    df: pd.DataFrame,
    product_to_id: dict,
    product_to_price: dict,
    product_to_cost: dict,
) -> Tuple[pd.DataFrame, Dict, Dict]:
    """Generates the order lines fact table."""
    order_lines = []
    order_totals = {}
    order_profit = {}

    for row in df.itertuples(index=False):
        order_id = row.transaction_id
        products = parse_product_list(row.product)

        if not products:
            continue

        num_products = len(products)
        total_items = int(row.total_items)

        quantities = split_quantity(total_items, num_products)

        for prod_name, qty in zip(products, quantities):
            if prod_name not in product_to_id:
                continue

            product_id = product_to_id[prod_name]
            unit_price = product_to_price[prod_name]
            cost_price = product_to_cost[prod_name]

            quantity = max(qty, 1)
            line_subtotal = round(unit_price * quantity, 2)
            line_cost = round(cost_price * quantity, 2)
            line_margin = round(line_subtotal - line_cost, 2)

            order_lines.append({
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "line_subtotal": line_subtotal,
                "line_cost": line_cost,
                "line_margin": line_margin,
            })

            order_totals[order_id] = order_totals.get(order_id, 0) + line_subtotal
            order_profit[order_id] = order_profit.get(order_id, 0) + line_margin

    order_lines_df = pd.DataFrame(order_lines)
    order_lines_df.insert(0, "order_line_id", range(1, len(order_lines_df) + 1))

    return order_lines_df, order_totals, order_profit


# ---------- SALE ORDERS TABLE ----------

def generate_orders_table(
    df: pd.DataFrame,
    promo_map: dict,
    order_totals: dict,
    order_profit: dict,
) -> pd.DataFrame:
    """Generates the sale orders fact table."""
    orders_df = df.rename(columns={
        "transaction_id": "order_id",
        "date": "order_date",
    }).copy()

    orders_df["promotion_id"] = orders_df["promotion"].map(promo_map)
    orders_df["total_cost"] = orders_df["order_id"].map(order_totals)
    orders_df["order_profit"] = orders_df["order_id"].map(order_profit)

    orders_df["basket_size"] = orders_df["product"].apply(
        lambda x: len(parse_product_list(x))
    )

    orders_df["source_system"] = "synthetic_csv"

    orders_df = orders_df[[
        "order_id",
        "order_date",
        "customer_id",
        "store_id",
        "total_cost",
        "order_profit",
        "basket_size",
        "payment_method",
        "discount_applied",
        "customer_category",
        "season",
        "promotion_id",
        "source_system",
    ]]

    return orders_df


# ---------- CUSTOMERS TABLE ----------

def generate_customers_table(df: pd.DataFrame, orders_df: pd.DataFrame) -> pd.DataFrame:
    """Builds an enriched customer dimension table."""
    orders_group = orders_df.groupby("customer_id")
    meta_group = df.groupby("customer_id")

    customers_df = pd.DataFrame({
        "customer_id": list(orders_group.groups.keys()),
        "customer_name": meta_group["customer_name"].first(),
        "customer_category": meta_group["customer_category"].first(),
        "city": meta_group["city"].first(),
        "region": meta_group["region"].first(),
        "first_purchase": orders_group["order_date"].min(),
        "last_purchase": orders_group["order_date"].max(),
        "total_spent": orders_group["total_cost"].sum(),
        "total_orders": orders_group.size(),
    }).reset_index(drop=True)

    return customers_df


# ---------- MAIN PIPELINE ----------

def generate_all_tables() -> Dict[str, int]:
    """Executes the full table generation pipeline."""
    print("🔄 Loading and cleaning data...")
    df = load_and_clean()

    print("📦 Generating products...")
    products_df, product_to_id, product_to_price, product_to_cost = generate_products_table(df)

    print("🏷 Generating promotions...")
    promotions_df, promo_map = generate_promotions_table(df)

    print("📦 Generating order lines...")
    order_lines_df, order_totals, order_profit = generate_order_lines_table(
        df, product_to_id, product_to_price, product_to_cost
    )

    print("🧾 Generating sale orders...")
    orders_df = generate_orders_table(df, promo_map, order_totals, order_profit)

    print("🏬 Generating stores...")
    stores_df = generate_stores_table(df)

    print("👥 Generating customers...")
    customers_df = generate_customers_table(df, orders_df)

    # Save all tables
    print("💾 Saving tables to:", OUTPUT_DIR)
    products_df.to_csv(os.path.join(OUTPUT_DIR, "products.csv"), index=False)
    customers_df.to_csv(os.path.join(OUTPUT_DIR, "customers.csv"), index=False)
    stores_df.to_csv(os.path.join(OUTPUT_DIR, "stores.csv"), index=False)
    promotions_df.to_csv(os.path.join(OUTPUT_DIR, "promotions.csv"), index=False)
    orders_df.to_csv(os.path.join(OUTPUT_DIR, "sale_orders.csv"), index=False)
    order_lines_df.to_csv(os.path.join(OUTPUT_DIR, "sale_order_lines.csv"), index=False)

    print("✅ All tables generated successfully.")

    return {
        "products": len(products_df),
        "customers": len(customers_df),
        "stores": len(stores_df),
        "promotions": len(promotions_df),
        "orders": len(orders_df),
        "order_lines": len(order_lines_df),
    }


if __name__ == "__main__":
    generate_all_tables()
