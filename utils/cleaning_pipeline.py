import pandas as pd
import numpy as np

# Region map for advanced analytics
REGION_MAP = {
    "New York": "East Coast",
    "Boston": "East Coast",
    "Miami": "South",
    "Atlanta": "South",
    "Chicago": "Midwest",
    "Dallas": "South",
    "Houston": "South",
    "Los Angeles": "West Coast",
    "San Francisco": "West Coast",
    "Seattle": "West Coast",
}

def load_data(path):
    return pd.read_csv(path)

def analysis(df):
    df['Promotion'] = df['Promotion'].replace(["", " ", "None"], "No Promotion")
    print(df.info())
    print((df.isna().sum() / len(df)) * 100)


def clean_transactions(df):
    """
    FULL upgraded cleaning + feature engineering.
    This prepares data for ERP table generation, ML, analytics.
    """

    # 1 — Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(' ', '_')
    )

    # 2 — Fix data types
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['total_cost'] = pd.to_numeric(df['total_cost'], errors='coerce')
    df['total_items'] = pd.to_numeric(df['total_items'], errors='coerce')
    df['discount_applied'] = df['discount_applied'].astype(bool)

    # 3 — Text cleaning
    text_cols = ['customer_name', 'product', 'payment_method',
                 'city', 'store_type', 'customer_category',
                 'season', 'promotion']
    for col in text_cols:
        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .str.title()
            .str.replace(r'\s+', ' ', regex=True)
        )

    # 4 — Promotion normalization
    df['promotion'] = df['promotion'].replace(
        ["", " ", "None", "Nan", "Na"], "No Promotion"
    )
    df['promotion'] = df['promotion'].fillna("No Promotion")

    # 5 — Remove invalid rows
    df = df[
        (df['total_cost'] > 0) &
        (df['total_items'] > 0) &
        (df['date'].notna())
    ]

    # 6 — Synthetic IDs
    df['customer_id'] = df['customer_name'].astype('category').cat.codes + 1
    df['store_id'] = (df['city'] + "_" + df['store_type']).astype('category').cat.codes + 1

    # 7 — Date features
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['weekday'] = df['date'].dt.weekday
    df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)
    df['quarter'] = df['date'].dt.quarter

    # Weekend signal
    df['is_weekend'] = df['weekday'].isin([5, 6]).astype(int)

    # Region field
    df['region'] = df['city'].map(REGION_MAP).fillna("Unknown")

    # Promotion flag
    df['promotion_flag'] = (df['promotion'] != 'No Promotion').astype(int)

    return df
