import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Read a CSV file and extract price data.')
    parser.add_argument('--file', '--input', type=str, required=True, help='Path to the input CSV file.')
    args = parser.parse_args()

    try:
        df = pd.read_csv(args.file, encoding='utf-8')
    except FileNotFoundError:
        print(f'Error: The file {args.file} was not found.')
        sys.exit(2)
    except pd.errors.EmptyDataError:
        print('Error: The file is empty.')
        sys.exit(2)
    except pd.errors.ParserError:
        print('Error: The file could not be parsed.')
        sys.exit(2)

    # Autodetect price column
    price_columns = ['close', 'price', 'last']
    price_column = None

    for col in price_columns:
        if col in df.columns:
            price_column = col
            break

    if price_column is None:
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            price_column = numeric_cols[-1]  # Last numeric column
        else:
            print('Error: No suitable price column found and no numeric columns available.')
            sys.exit(2)

    if df[price_column].isnull().all():
        print(f'Error: The column {price_column} contains only null values.')
        sys.exit(2)

    print(f'Extracted price data from column: {price_column}')
    print(df[price_column].describe())


if __name__ == '__main__':
    main()