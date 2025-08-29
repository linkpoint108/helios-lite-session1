import argparse
import pandas as pd
import sys

# Function to find the price column
def find_price_column(df):
    common_headers = ['close', 'price', 'last']
    for header in common_headers:
        if header in df.columns:
            return header
    # If no common header found, return the last numeric column
    numeric_cols = df.select_dtypes(include=['number']).columns
    return numeric_cols[-1] if not numeric_cols.empty else None

# Main function
def main():
    parser = argparse.ArgumentParser(description='Analyze price data from a CSV file.')
    parser.add_argument('--file', type=str, help='Path to the input CSV file.')
    parser.add_argument('--input', type=str, help='Path to the input CSV file (alias for --file).')
    parser.add_argument('--window', type=int, required=True, help='Minimum number of rows required for analysis.')
    args = parser.parse_args()

    # Determine the input file
    input_file = args.file or args.input
    if not input_file:
        print('Error: No input file provided. Use --file or --input to specify a CSV file.\n')
        sys.exit(2)

    # Read the CSV file
    try:
        df = pd.read_csv(input_file, encoding='utf-8')
    except FileNotFoundError:
        print(f'Error: The file {input_file} was not found.\n')
        sys.exit(2)
    except pd.errors.EmptyDataError:
        print('Error: The file is empty.\n')
        sys.exit(2)
    except ModuleNotFoundError:
        print('Error: pandas is not installed. Please install it using `pip install pandas`.\n')
        sys.exit(2)

    # Check if there are enough rows
    if len(df) < args.window:
        print(f'Error: The file must contain at least {args.window} rows. Found: {len(df)} rows.\n')
        sys.exit(2)

    # Find the price column
    price_col = find_price_column(df)
    if price_col is None:
        print('Error: No valid price column found in the data.\n')
        sys.exit(2)

    # Print basic metrics
    print(f'Analyzing price data from column: {price_col}')
    print(f'Total rows: {len(df)}')
    print(f'Price column data:')
    print(df[price_col].describe())

if __name__ == '__main__':
    main()