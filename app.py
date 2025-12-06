import os
from dotenv import load_dotenv
import pandas as pd
from utils.preprocessing import generate_all_tables
from core.analytics_engine import *


load_dotenv()

def main():
    
    # generate_all_tables()
    # print("All tables generated successfully.")

    # STEP 2 — Load all tables
    tables = load_tables()

    # STEP 3 — Compute high-level business summary
    summary = compute_business_summary()
    print("📊 Business Summary:")
    print(summary)

    print(sales_by_store())
    print(customer_rfm())
    print(repeat_vs_new_customers())
    print(compute_business_summary())




if __name__ == '__main__':
    main()

