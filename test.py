import unittest
import pandas as pd
import numpy as np
from datetime import datetime
from io import StringIO

from core.analytics_engine import AnalyticsEngine
from utils.cleaning_pipeline import clean_transactions
from utils.preprocessing import parse_product_list, assign_product_category, split_quantity

class TestCleaningPipeline(unittest.TestCase):
    def test_clean_transactions(self):
        # Mock raw data
        raw_data = """date,customer_name,product,total_cost,total_items,city,store_type,promotion
2023-01-01, john-doe ,"['Apple', 'Milk']",10.5,2,New York,Supermarket,None
2023-01-02,jane smith,"['Bread']",5.0,1,Boston,Convenience,SALE
"""
        df_raw = pd.read_csv(StringIO(raw_data))
        df_cleaned = clean_transactions(df_raw)

        self.assertEqual(len(df_cleaned), 2)
        self.assertIn('customer_id', df_cleaned.columns)
        self.assertIn('region', df_cleaned.columns)
        self.assertEqual(df_cleaned.iloc[0]['customer_name'], "John-Doe")
        self.assertEqual(df_cleaned.iloc[0]['promotion'], "No Promotion")
        self.assertEqual(df_cleaned.iloc[0]['region'], "East Coast")

class TestPreprocessing(unittest.TestCase):
    def test_parse_product_list(self):
        self.assertEqual(parse_product_list("['A', 'B']"), ['A', 'B'])
        self.assertEqual(parse_product_list(123), [])
        self.assertEqual(parse_product_list("invalid"), [])

    def test_assign_product_category(self):
        self.assertEqual(assign_product_category("Whole Milk"), "Dairy")
        self.assertEqual(assign_product_category("Green Apple"), "Fruits")
        self.assertEqual(assign_product_category("Sourdough Bread"), "Bakery")
        self.assertEqual(assign_product_category("Random Item"), "General")

    def test_split_quantity(self):
        self.assertEqual(sum(split_quantity(10, 3)), 10)
        self.assertEqual(len(split_quantity(10, 3)), 3)
        self.assertEqual(split_quantity(2, 5), [1, 1, 1, 1, 1]) # Case where total < num

class TestAnalyticsEngine(unittest.TestCase):
    def setUp(self):
        # Create mock DFS for the engine
        self.orders = pd.DataFrame({
            "order_id": [1, 2],
            "order_date": pd.to_datetime(["2023-01-01", "2023-01-02"]),
            "customer_id": [101, 102],
            "store_id": [1, 1],
            "total_cost": [100.0, 200.0],
            "order_profit": [20.0, 50.0],
            "basket_size": [2, 3]
        })
        self.order_lines = pd.DataFrame({
            "order_id": [1, 1, 2],
            "product_id": [501, 502, 501],
            "quantity": [1, 1, 2],
            "line_subtotal": [40.0, 60.0, 200.0],
            "line_margin": [10.0, 10.0, 50.0]
        })
        self.products = pd.DataFrame({
            "product_id": [501, 502],
            "product_name": ["Product A", "Product B"],
            "product_category": ["Cat 1", "Cat 2"]
        })
        self.customers = pd.DataFrame({
            "customer_id": [101, 102],
            "customer_name": ["Alice", "Bob"],
            "city": ["NY", "LA"],
            "region": ["East", "West"],
            "last_purchase": pd.to_datetime(["2023-01-01", "2023-01-02"]),
            "total_spent": [100.0, 200.0],
            "total_orders": [1, 1]
        })
        self.stores = pd.DataFrame({
            "store_id": [1],
            "city": ["NY"],
            "store_type": ["Super"],
            "region": ["East"]
        })

        self.engine = AnalyticsEngine(data_dir="mock")
        # Inject mock data directly into the cache to avoid file loading
        self.engine._tables = {
            "orders": self.orders,
            "order_lines": self.order_lines,
            "products": self.products,
            "customers": self.customers,
            "stores": self.stores
        }

    def test_kpis(self):
        self.assertEqual(self.engine.total_sales(), 300.0)
        self.assertEqual(self.engine.total_profit(), 70.0)
        self.assertEqual(self.engine.average_order_value(), 150.0)

    def test_sales_by_product(self):
        res = self.engine.sales_by_product()
        self.assertEqual(len(res), 2)
        # Product 501 has revenue 40 + 200 = 240
        self.assertEqual(res.iloc[0]['total_revenue'], 240.0)

    def test_business_summary(self):
        summary = self.engine.compute_business_summary()
        self.assertEqual(summary["total_sales"], 300.0)
        self.assertEqual(summary["num_orders"], 2)
        self.assertEqual(summary["num_customers"], 2)

class TestModels(unittest.TestCase):
    def test_rmse(self):
        from models.evaluate_model import rmse
        y_true = [3, -0.5, 2, 7]
        y_pred = [2.5, 0.0, 2, 8]
        # (3-2.5)^2 = 0.25
        # (-0.5-0)^2 = 0.25
        # (2-2)^2 = 0
        # (7-8)^2 = 1
        # Mean = (0.25 + 0.25 + 0 + 1) / 4 = 1.5 / 4 = 0.375
        # Sqrt = 0.61237...
        self.assertAlmostEqual(rmse(y_true, y_pred), 0.6123724, places=6)

if __name__ == "__main__":
    unittest.main()
