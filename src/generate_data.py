# src/generate_data.py
# Run automatically by the scheduler before each report cycle
import pandas as pd
import numpy as np
from datetime import date, timedelta
import random, os

CATEGORIES = ['Technology', 'Furniture', 'Office Supplies']
SUB_CATS = {'Technology': ['Phones', 'Laptops', 'Accessories', 'Monitors'],
            'Furniture': ['Chairs', 'Tables', 'Bookcases', 'Furnishings'],
            'Office Supplies': ['Paper', 'Binders', 'Storage', 'Art']}
REGIONS = ['West', 'East', 'Central', 'South']
SEGMENTS = ['Consumer', 'Corporate', 'Home Office']
SHIP_MODES = ['Standard Class', 'Second Class', 'First Class', 'Same Day']

def generate_weekly_sales(n_rows: int = 200,
                          week_start: date = None) -> pd.DataFrame:
    if week_start is None:
        week_start = date.today() - timedelta(days=date.today().weekday())

    rng = np.random.default_rng(seed=int(week_start.strftime('%Y%W')))

    categories = rng.choice(CATEGORIES, size=n_rows)
    sub_cats = [rng.choice(SUB_CATS[c]) for c in categories]
    quantities = rng.integers(1, 15, size=n_rows)
    unit_price = rng.uniform(10, 800, size=n_rows).round(2)
    discounts = rng.choice([0, 0.1, 0.2, 0.3, 0.4], size=n_rows,
                           p=[0.5, 0.2, 0.15, 0.1, 0.05])
    sales = (unit_price * quantities * (1 - discounts)).round(2)
    profit_pct = rng.uniform(-0.15, 0.45, size=n_rows)
    profit = (sales * profit_pct).round(2)

    order_dates = [week_start + timedelta(days=int(rng.integers(0, 7)))
                   for _ in range(n_rows)]

    df = pd.DataFrame({
        'order_date': order_dates,
        'region': rng.choice(REGIONS, size=n_rows),
        'segment': rng.choice(SEGMENTS, size=n_rows),
        'ship_mode': rng.choice(SHIP_MODES, size=n_rows),
        'category': categories,
        'sub_category': sub_cats,
        'quantity': quantities,
        'unit_price': unit_price,
        'discount': discounts,
        'sales': sales,
        'profit': profit,
    })
    df['profit_margin'] = (df['profit'] / df['sales'].replace(0, np.nan)).round(4)
    df['is_loss'] = (df['profit'] < 0).astype(int)
    df['week_label'] = week_start.strftime('W%W-%Y')
    return df

if __name__ == '__main__':
    df = generate_weekly_sales()
    os.makedirs('data/weekly', exist_ok=True)
    fname = f"data/weekly/sales_{date.today().strftime('%Y-%m-%d')}.csv"
    df.to_csv(fname, index=False)
    print(f'Generated {len(df)} rows  →  {fname}')