import pandas as pd
import numpy as np
import os

def clean_data(input_path, output_path):
    print(f"Loading raw data from {input_path}...")
    df = pd.read_csv(input_path)
    
    # 1. Handle Duplicates
    initial_rows = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {initial_rows - len(df)} duplicate rows.")
    
    # 2. Standardize Formats (Dates)
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', dayfirst=True, errors='coerce')
    
    # 3. Standardize Categorical Labels
    df['Category'] = df['Category'].str.strip().str.title()
    
    # 4. Handle Missing Values
    # Drop rows where Date or Category is missing
    df = df.dropna(subset=['Date', 'Category'])
    
    # Fill missing Prices and Quantities with median
    df['Price'] = df['Price'].fillna(df['Price'].median())
    df['Quantity'] = df['Quantity'].fillna(df['Quantity'].median())
    
    # 5. Handle Outliers (e.g., Price > 3 std devs)
    price_mean = df['Price'].mean()
    price_std = df['Price'].std()
    upper_bound = price_mean + 3 * price_std
    outliers = df[df['Price'] > upper_bound]
    print(f"Capping {len(outliers)} outliers in 'Price' column.")
    df.loc[df['Price'] > upper_bound, 'Price'] = upper_bound
    
    # Calculate Total Sales
    df['Total_Sales'] = df['Price'] * df['Quantity']
    
    # Round currency columns to 2 decimal places
    df['Price'] = df['Price'].round(2)
    df['Total_Sales'] = df['Total_Sales'].round(2)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to {output_path}")

if __name__ == "__main__":
    raw_file = 'data/raw/messy_sales_data.csv'
    clean_file = 'data/processed/clean_sales_data.csv'
    clean_data(raw_file, clean_file)
