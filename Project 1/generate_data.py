import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

def generate_messy_data():
    os.makedirs('data/raw', exist_ok=True)
    
    np.random.seed(42)
    random.seed(42)
    
    n_rows = 500
    
    # Generate dates with some messy formats
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=random.randint(0, 365)) for _ in range(n_rows)]
    date_strs = []
    for d in dates:
        if random.random() < 0.1:
            date_strs.append(d.strftime('%d-%m-%Y')) # Different format
        elif random.random() < 0.05:
            date_strs.append(np.nan) # Missing date
        else:
            date_strs.append(d.strftime('%Y-%m-%d'))
            
    # Generate categories
    categories = ['Electronics', 'Clothing', 'Home', 'Toys', 'Sports']
    messy_categories = []
    for _ in range(n_rows):
        if random.random() < 0.05:
            messy_categories.append(np.nan)
        elif random.random() < 0.05:
            messy_categories.append('   ' + random.choice(categories).lower() + '  ') # Whitespace and lowercase
        else:
            messy_categories.append(random.choice(categories))
            
    # Generate prices with outliers and missing values
    prices = np.random.normal(100, 30, n_rows)
    for i in range(n_rows):
        if random.random() < 0.05:
            prices[i] = np.nan
        elif random.random() < 0.02:
            prices[i] = prices[i] * 100 # Outlier
        
        # Ensure price is positive
        if not np.isnan(prices[i]) and prices[i] < 0:
            prices[i] = abs(prices[i])

    # Generate quantities
    quantities = np.random.randint(1, 10, n_rows).astype(float)
    for i in range(n_rows):
        if random.random() < 0.03:
            quantities[i] = np.nan
            
    # Generate Region
    regions = ['North', 'South', 'East', 'West']
    sales_regions = [random.choice(regions) for _ in range(n_rows)]

    # Create DataFrame
    df = pd.DataFrame({
        'TransactionID': range(1, n_rows + 1),
        'Date': date_strs,
        'Category': messy_categories,
        'Region': sales_regions,
        'Price': prices,
        'Quantity': quantities
    })
    
    # Add some duplicate rows
    duplicates = df.sample(n=25, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    df.to_csv('data/raw/messy_sales_data.csv', index=False)
    print("Messy dataset created at data/raw/messy_sales_data.csv")

if __name__ == '__main__':
    generate_messy_data()
