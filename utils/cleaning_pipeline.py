import pandas as pd
import numpy as np
from typing import Dict

# Region map for advanced analytics
REGION_MAP: Dict[str, str] = {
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

def load_data(path: str) -> pd.DataFrame:
    """Loads a CSV file into a pandas DataFrame."""
    try:
        return pd.read_csv(path)
    except Exception as e:
        print(f"Error loading data from {path}: {e}")
        raise

def analysis(df: pd.DataFrame) -> None:
    """Prints basic summary information about the DataFrame."""
    if 'Promotion' in df.columns:
        df['Promotion'] = df['Promotion'].replace(["", " ", "None"], "No Promotion")
    print(df.info())
    print("\nMissing Values Percentage:")
    print((df.isna().sum() / len(df)) * 100)


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """
    FULL upgraded cleaning + feature engineering.
    This prepares data for ERP table generation, ML, analytics.
    """
    if df.empty:
        return df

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
    
    if 'discount_applied' in df.columns:
        df['discount_applied'] = df['discount_applied'].fillna(False).astype(bool)

    # 3 — Text cleaning
    text_cols = ['customer_name', 'product', 'payment_method',
                 'city', 'store_type', 'customer_category',
                 'season', 'promotion']
    
    for col in text_cols:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .str.title()
                .str.replace(r'\s+', ' ', regex=True)
            )

    # 4 — Promotion normalization
    if 'promotion' in df.columns:
        df['promotion'] = df['promotion'].replace(
            ["", " ", "None", "Nan", "Na", "nan"], "No Promotion"
        )
        df['promotion'] = df['promotion'].fillna("No Promotion")

    # 5 — Remove invalid rows
    df = df[
        (df['total_cost'] > 0) &
        (df['total_items'] > 0) &
        (df['date'].notna())
    ].copy()

    # 6 — Synthetic IDs
    if 'customer_name' in df.columns:
        df['customer_id'] = df['customer_name'].astype('category').cat.codes + 1
    if 'city' in df.columns and 'store_type' in df.columns:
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
    if 'city' in df.columns:
        df['region'] = df['city'].map(REGION_MAP).fillna("Unknown")

    # Promotion flag
    if 'promotion' in df.columns:
        df['promotion_flag'] = (df['promotion'] != 'No Promotion').astype(int)

    return df
