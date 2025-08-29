import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Calculate rolling average of a price/close column in a CSV file.')
    parser.add_argument('--file', type=str, help='Path to the input CSV file.')
    parser.add_argument('--input', type=str, help='Path to the input CSV file (alias for --file).')
    parser.add_argument('--window', type=int, default=5, help='Window size for rolling average (default: 5).')
    args = parser.parse_args()

    # Determine the input file
    input_file = args.file or args.input
    if not input_file:
        print('Error: No input file provided.', file=sys.stderr)
        sys.exit(2)

    try:
        # Read the CSV file
        df = pd.read_csv(input_file, encoding='utf-8')
    except FileNotFoundError:
        print(f'Error: File not found: {input_file}', file=sys.stderr)
        sys.exit(2)
    except pd.errors.EmptyDataError:
        print('Error: No data in file.', file=sys.stderr)
        sys.exit(2)

    # Autodetect price/close column
    price_columns = ['close', 'price', 'last']
    close_col = None
    for col in price_columns:
        if col in df.columns:
            close_col = col
            break
    if close_col is None:
        # Fallback to last numeric column
        numeric_cols = df.select_dtypes(include='number').columns
        if len(numeric_cols) > 0:
            close_col = numeric_cols[-1]
        else:
            print('Error: No numeric columns found.', file=sys.stderr)
            sys.exit(2)

    # Coerce to numeric and drop NA
    df[close_col] = pd.to_numeric(df[close_col], errors='coerce')
    df = df.dropna(subset=[close_col])

    if len(df) < args.window:
        print('Error: Not enough data to calculate rolling average.', file=sys.stderr)
        sys.exit(2)

    # Calculate rolling average
    df[f'{close_col}_rolling_avg'] = df[close_col].rolling(window=args.window).mean()

    # Print results
    print(df[[close_col, f'{close_col}_rolling_avg']])


if __name__ == '__main__':
    main()