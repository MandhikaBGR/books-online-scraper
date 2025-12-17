import pandas as pd
import os
import glob
import re
from datetime import datetime

# CONFIGURATION
INPUT_FOLDER = 'RESULTS'
EXCHANGE_RATE_GBP_TO_USD = 1.27  # Assumption: 1 GBP = 1.27 USD

def get_latest_file(folder_path):
    """Find the latest raw CSV file in the results folder."""
    list_of_files = glob.glob(os.path.join(folder_path, '*.csv'))
    # Filter only raw files (exclude analysis results)
    list_of_files = [f for f in list_of_files if 'raw_books' in os.path.basename(f)]
    
    if not list_of_files:
        return None
    return max(list_of_files, key=os.path.getctime)

def parse_rating(rating_class_str):
    """Convert rating text class (e.g., 'star-rating Five') to integer."""
    if pd.isna(rating_class_str):
        return 0
    
    # Map text numbers to integers
    mapping = {
        'One': 1,
        'Two': 2,
        'Three': 3,
        'Four': 4,
        'Five': 5
    }
    
    for key, value in mapping.items():
        if key in str(rating_class_str):
            return value
    return 0

def clean_price(price_str):
    """Remove currency symbol (£) and convert to float."""
    if pd.isna(price_str):
        return 0.0
    # Remove non-numeric characters except '.'
    clean_str = re.sub(r'[^\d.]', '', str(price_str))
    try:
        return float(clean_str)
    except ValueError:
        return 0.0

def main():
    print("--- STARTING DATA ANALYSIS ---")
    
    # 1. Load Latest Data
    latest_file = get_latest_file(INPUT_FOLDER)
    if not latest_file:
        print(f"Error: No raw CSV file found in '{INPUT_FOLDER}'.")
        return
    
    print(f"Loading data from: {latest_file}")
    df = pd.read_csv(latest_file)
    
    # 2. Data Cleaning & Transformation
    print("\n[Processing Data...]")
    
    # A. Convert Rating (Text -> Int)
    df['Rating_Num'] = df['Rating_Class'].apply(parse_rating)
    
    # B. Clean Price (Text -> Float GBP)
    df['Price_GBP'] = df['Price_Raw'].apply(clean_price)
    
    # C. Convert Currency (GBP -> USD)
    df['Price_USD'] = df['Price_GBP'] * EXCHANGE_RATE_GBP_TO_USD
    df['Price_USD'] = df['Price_USD'].round(2) # Round to 2 decimal places
    
    print(f"Data processed. Sample price: £{df['Price_GBP'].iloc[0]} -> ${df['Price_USD'].iloc[0]}")

    # 3. Statistical Analysis
    avg_price = df['Price_USD'].mean()
    print(f"\n[Statistics]")
    print(f"Total Books: {len(df)}")
    print(f"Average Price: ${avg_price:.2f}")
    
    # 4. Filter: Best Value Books
    # Criteria: Rating is 5 AND Price is below average
    best_value_books = df[
        (df['Rating_Num'] == 5) & 
        (df['Price_USD'] < avg_price)
    ].sort_values(by='Price_USD', ascending=True) # Cheapest first
    
    print(f"Found {len(best_value_books)} 'Best Value' books (5 Stars & Below Average Price).")
    
    # 5. Save Results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    
    # Save Full Cleaned Data
    path_full = os.path.join(INPUT_FOLDER, f"clean_books_full_{timestamp}.csv")
    df.to_csv(path_full, index=False)
    
    # Save Best Value Recommendations
    path_best = os.path.join(INPUT_FOLDER, f"best_value_recommendations_{timestamp}.xlsx")
    best_value_books.to_excel(path_best, index=False)
    
    print("\n[Success]")
    print(f"Full Cleaned Data saved to: {path_full}")
    print(f"Recommendations saved to: {path_best}")

if __name__ == "__main__":
    main()