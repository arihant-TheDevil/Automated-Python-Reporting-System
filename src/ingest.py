# src/ingest.py
# Load, validate, compute KPIs from CSV
import pandas as pd
import os
from datetime import date

def load_and_validate_data(csv_path: str) -> pd.DataFrame:
    """Load CSV and perform basic validation."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Data file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    required_cols = ['order_date', 'region', 'segment', 'ship_mode', 'category',
                     'sub_category', 'quantity', 'unit_price', 'discount', 'sales', 'profit']

    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    # Convert dates
    df['order_date'] = pd.to_datetime(df['order_date'])

    # Basic validations
    assert (df['quantity'] > 0).all(), "Quantity must be positive"
    assert (df['unit_price'] >= 0).all(), "Unit price must be non-negative"
    assert (df['discount'].between(0, 1)).all(), "Discount must be between 0 and 1"
    assert (df['sales'] >= 0).all(), "Sales must be non-negative"

    return df

def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute key performance indicators."""
    kpis = {}

    # Overall metrics
    kpis['total_sales'] = df['sales'].sum()
    kpis['total_profit'] = df['profit'].sum()
    kpis['total_orders'] = len(df)
    kpis['avg_order_value'] = df['sales'].mean()
    kpis['profit_margin'] = (df['profit'].sum() / df['sales'].sum()) * 100
    kpis['loss_percentage'] = (df['profit'] < 0).mean() * 100

    # By category
    kpis['sales_by_category'] = df.groupby('category')['sales'].sum().to_dict()
    kpis['profit_by_category'] = df.groupby('category')['profit'].sum().to_dict()

    # By region
    kpis['sales_by_region'] = df.groupby('region')['sales'].sum().to_dict()
    kpis['profit_by_region'] = df.groupby('region')['profit'].sum().to_dict()

    # By segment
    kpis['sales_by_segment'] = df.groupby('segment')['sales'].sum().to_dict()

    # Top products (by sales)
    kpis['top_subcategories'] = df.groupby('sub_category')['sales'].sum().nlargest(5).to_dict()

    # Weekly label
    kpis['week_label'] = df['week_label'].iloc[0] if 'week_label' in df.columns else 'Unknown'

    return kpis

def ingest_data(csv_path: str = None) -> tuple:
    """Main ingest function: load data and compute KPIs."""
    if csv_path is None:
        # Find latest CSV in data/weekly
        weekly_dir = 'data/weekly'
        csv_files = [f for f in os.listdir(weekly_dir) if f.endswith('.csv')]
        if not csv_files:
            raise FileNotFoundError("No CSV files found in data/weekly")
        latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join(weekly_dir, x)))
        csv_path = os.path.join(weekly_dir, latest_csv)

    df = load_and_validate_data(csv_path)
    kpis = compute_kpis(df)

    return df, kpis

if __name__ == '__main__':
    df, kpis = ingest_data()
    print(f"Loaded {len(df)} rows from {df['week_label'].iloc[0]}")
    print(f"Total Sales: ${kpis['total_sales']:,.2f}")
    print(f"Total Profit: ${kpis['total_profit']:,.2f}")
    print(f"Profit Margin: {kpis['profit_margin']:.1f}%")