# src/charts.py
# Render matplotlib charts for embedding
import matplotlib.pyplot as plt
import pandas as pd
import os

def create_sales_by_category_chart(df: pd.DataFrame, output_path: str):
    """Create bar chart of sales by category."""
    sales_by_cat = df.groupby('category')['sales'].sum().sort_values(ascending=False)

    plt.figure(figsize=(10, 6))
    sales_by_cat.plot(kind='bar', color='skyblue')
    plt.title('Sales by Category', fontsize=16, fontweight='bold')
    plt.xlabel('Category', fontsize=12)
    plt.ylabel('Sales ($)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def create_profit_by_region_chart(df: pd.DataFrame, output_path: str):
    """Create bar chart of profit by region."""
    profit_by_region = df.groupby('region')['profit'].sum().sort_values(ascending=False)

    plt.figure(figsize=(10, 6))
    colors = ['green' if x >= 0 else 'red' for x in profit_by_region.values]
    profit_by_region.plot(kind='bar', color=colors)
    plt.title('Profit by Region', fontsize=16, fontweight='bold')
    plt.xlabel('Region', fontsize=12)
    plt.ylabel('Profit ($)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def create_sales_trend_chart(df: pd.DataFrame, output_path: str):
    """Create line chart of daily sales."""
    daily_sales = df.groupby('order_date')['sales'].sum()

    plt.figure(figsize=(12, 6))
    daily_sales.plot(kind='line', marker='o', color='orange')
    plt.title('Daily Sales Trend', fontsize=16, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Sales ($)', fontsize=12)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def create_segment_pie_chart(df: pd.DataFrame, output_path: str):
    """Create pie chart of sales by segment."""
    sales_by_segment = df.groupby('segment')['sales'].sum()

    plt.figure(figsize=(8, 8))
    sales_by_segment.plot(kind='pie', autopct='%1.1f%%', startangle=90,
                         colors=['lightblue', 'lightgreen', 'lightcoral'])
    plt.title('Sales Distribution by Segment', fontsize=16, fontweight='bold')
    plt.ylabel('')  # Remove default ylabel
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def generate_all_charts(df: pd.DataFrame, output_dir: str = 'outputs/charts'):
    """Generate all charts and save to output directory."""
    os.makedirs(output_dir, exist_ok=True)

    charts = [
        ('sales_by_category.png', create_sales_by_category_chart),
        ('profit_by_region.png', create_profit_by_region_chart),
        ('sales_trend.png', create_sales_trend_chart),
        ('segment_pie.png', create_segment_pie_chart),
    ]

    for filename, func in charts:
        output_path = os.path.join(output_dir, filename)
        func(df, output_path)
        print(f"Generated chart: {output_path}")

if __name__ == '__main__':
    # For testing, load sample data
    from ingest import ingest_data
    df, _ = ingest_data()
    generate_all_charts(df)