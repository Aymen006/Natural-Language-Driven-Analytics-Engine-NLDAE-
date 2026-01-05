import os
import pandas as pd
from typing import Dict, Optional, Any

class AnalyticsEngine:
    """
    Core engine for computing retail analytics metrics.
    Caches tables to avoid redundant file I/O.
    """
    def __init__(self, data_dir: str = "./generated_tables"):
        self.data_dir = data_dir
        self._tables: Dict[str, pd.DataFrame] = {}

    def load_tables(self, force_reload: bool = False) -> Dict[str, pd.DataFrame]:
        """Loads and caches ERP tables from CSV."""
        if self._tables and not force_reload:
            return self._tables

        print(f"\n▶️ Loading tables from {self.data_dir}...")
        
        required_files = {
            "orders": "sale_orders.csv",
            "order_lines": "sale_order_lines.csv",
            "products": "products.csv",
            "customers": "customers.csv",
            "stores": "stores.csv"
        }

        loaded_tables = {}
        try:
            for key, filename in required_files.items():
                path = os.path.join(self.data_dir, filename)
                if not os.path.exists(path):
                    raise FileNotFoundError(f"Missing required data file: {path}")
                
                parse_dates = []
                if key == "orders":
                    parse_dates = ["order_date"]
                elif key == "customers":
                    parse_dates = ["first_purchase", "last_purchase"]
                
                loaded_tables[key] = pd.read_csv(path, parse_dates=parse_dates)
            
            self._tables = loaded_tables
            print("   ✔ Tables loaded successfully")
        except Exception as e:
            print(f"   ❌ Error loading tables: {e}")
            raise

        return self._tables

    def get_table(self, name: str) -> pd.DataFrame:
        """Helper to get a specific table, ensuring tables are loaded."""
        return self.load_tables().get(name)

    # ============= BASIC METRICS ============= #

    def total_sales(self) -> float:
        orders = self.get_table("orders")
        return float(orders["total_cost"].sum())

    def total_profit(self) -> float:
        orders = self.get_table("orders")
        return float(orders["order_profit"].sum())

    def average_order_value(self) -> float:
        orders = self.get_table("orders")
        return float(orders["total_cost"].mean())

    def sales_over_time(self, freq: str = "M") -> pd.DataFrame:
        orders = self.get_table("orders")
        ts = orders.set_index("order_date")["total_cost"].resample(freq).sum()
        return ts.reset_index(name="total_sales")

    def profit_over_time(self, freq: str = "M") -> pd.DataFrame:
        orders = self.get_table("orders")
        ts = orders.set_index("order_date")["order_profit"].resample(freq).sum()
        return ts.reset_index(name="total_profit")

    def sales_growth_over_time(self, freq: str = "M") -> pd.DataFrame:
        df = self.sales_over_time(freq)
        df["growth_rate"] = df["total_sales"].pct_change()
        return df

    # ============= PRODUCT & CATEGORY ============= #

    def sales_by_product(self, top_n: int = 20) -> pd.DataFrame:
        lines = self.get_table("order_lines")
        products = self.get_table("products")

        merged = lines.merge(products, on="product_id", how="left")
        grouped = merged.groupby(["product_id", "product_name"], as_index=False).agg(
            total_quantity=("quantity", "sum"),
            total_revenue=("line_subtotal", "sum"),
            total_margin=("line_margin", "sum")
        )
        return grouped.sort_values("total_revenue", ascending=False).head(top_n)

    def sales_by_category(self) -> pd.DataFrame:
        lines = self.get_table("order_lines")
        products = self.get_table("products")

        merged = lines.merge(products, on="product_id", how="left")
        grouped = merged.groupby("product_category", as_index=False).agg(
            total_quantity=("quantity", "sum"),
            total_revenue=("line_subtotal", "sum"),
            total_margin=("line_margin", "sum")
        )
        return grouped.sort_values("total_revenue", ascending=False)

    def category_trend_over_time(self, freq: str = "M") -> pd.DataFrame:
        orders = self.get_table("orders")
        lines = self.get_table("order_lines")
        products = self.get_table("products")

        lines_merged = lines.merge(orders[["order_id", "order_date"]], on="order_id", how="left")
        lines_merged = lines_merged.merge(products[["product_id", "product_category"]], on="product_id", how="left")
        lines_merged.set_index("order_date", inplace=True)

        grouped = lines_merged.groupby([pd.Grouper(freq=freq), "product_category"])["line_subtotal"].sum().reset_index()
        return grouped.rename(columns={"line_subtotal": "total_revenue"})

    # ============= STORE PERFORMANCE ============= #

    def sales_by_store(self) -> pd.DataFrame:
        orders = self.get_table("orders")
        stores = self.get_table("stores")

        merged = orders.merge(stores, on="store_id", how="left")
        grouped = merged.groupby(["store_id", "city", "store_type", "region"], as_index=False).agg(
            total_revenue=("total_cost", "sum"),
            total_profit=("order_profit", "sum"),
            avg_basket_size=("basket_size", "mean")
        )
        return grouped.sort_values("total_revenue", ascending=False)

    def sales_by_region(self) -> pd.DataFrame:
        orders = self.get_table("orders")
        stores = self.get_table("stores")

        merged = orders.merge(stores[["store_id", "region"]], on="store_id", how="left")
        grouped = merged.groupby("region", as_index=False).agg(
            total_revenue=("total_cost", "sum"),
            total_profit=("order_profit", "sum")
        )
        return grouped.sort_values("total_revenue", ascending=False)

    # ============= CUSTOMER ANALYTICS ============= #

    def customer_rfm(self) -> pd.DataFrame:
        customers = self.get_table("customers").copy()
        today = customers["last_purchase"].max()

        customers["recency_days"] = (today - customers["last_purchase"]).dt.days
        customers["frequency"] = customers["total_orders"]
        customers["monetary"] = customers["total_spent"]

        return customers[[
            "customer_id", "customer_name", "city", "region",
            "recency_days", "frequency", "monetary"
        ]]

    def customer_segments_by_spend(self) -> pd.DataFrame:
        customers = self.get_table("customers").copy()
        bins = [0, 100, 500, 1000, 5000, float('inf')]
        labels = ["Very Low", "Low", "Medium", "High", "VIP"]

        customers["spend_segment"] = pd.cut(customers["total_spent"], bins=bins, labels=labels, right=False)
        grouped = customers.groupby("spend_segment", as_index=False).agg(
            customers=("customer_id", "nunique"),
            total_revenue=("total_spent", "sum")
        )
        return grouped

    def repeat_vs_new_customers(self) -> Dict[str, Any]:
        orders = self.get_table("orders")
        counts = orders.groupby("customer_id")["order_id"].count()

        new_customers = (counts == 1).sum()
        repeat_customers = (counts > 1).sum()
        total = len(counts)

        return {
            "new_customers": int(new_customers),
            "repeat_customers": int(repeat_customers),
            "percent_new": float(new_customers / total * 100.0) if total > 0 else 0,
            "percent_repeat": float(repeat_customers / total * 100.0) if total > 0 else 0,
        }

    # ============= HIGH LEVEL SUMMARY ============= #

    def compute_business_summary(self) -> Dict[str, Any]:
        orders = self.get_table("orders")
        products = self.get_table("products")
        customers = self.get_table("customers")
        stores = self.get_table("stores")

        return {
            "total_sales": float(orders["total_cost"].sum()),
            "total_profit": float(orders["order_profit"].sum()),
            "average_order_value": float(orders["total_cost"].mean()),
            "num_orders": int(len(orders)),
            "num_customers": int(len(customers)),
            "num_products": int(len(products)),
            "num_stores": int(len(stores)),
        }

# ============= COMPATIBILITY WRAPPERS (Optional) ============= #
# These allow existing code to work if it called functions directly.

_engine = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = AnalyticsEngine()
    return _engine

def total_sales(): return get_engine().total_sales()
def total_profit(): return get_engine().total_profit()
def average_order_value(): return get_engine().average_order_value()
def compute_business_summary(): return get_engine().compute_business_summary()

if __name__ == "__main__":
    # Quick live test
    engine = AnalyticsEngine()
    try:
        summary = engine.compute_business_summary()
        print("\n--- Business Summary ---")
        for k, v in summary.items():
            print(f"{k}: {v}")
    except Exception as e:
        print(f"Could not run live test: {e}")
