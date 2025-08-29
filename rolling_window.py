import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Compute rolling mean and std for price data.')
    parser.add_argument('--file', '--input', required=True, help='Path to the CSV file containing price data.')
    parser.add_argument('--window', type=int, default=20, help='Window size for rolling calculations (default: 20).')
    parser.add_argument('--z', type=float, default=1.0, help='Z-score for classification (default: 1.0).')
    args = parser.parse_args()

    try:
        data = pd.read_csv(args.file)
    except FileNotFoundError:
        print(f'Error: The file {args.file} was not found.')
        sys.exit(2)
    except pd.errors.EmptyDataError:
        print('Error: The file is empty.')
        sys.exit(2)
    except Exception as e:
        print(f'An unexpected error occurred: {e}')
        sys.exit(2)

    # Detect price column
    price_column = None
    for col in ['close', 'price', 'last']:
        if col in data.columns:
            price_column = col
            break
    if price_column is None:
        numeric_cols = data.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            price_column = numeric_cols[-1]
        else:
            print('Error: No numeric columns found in the data.')
            sys.exit(2)

    if len(data) < args.window:
        print(f'Error: The dataset has fewer rows ({len(data)}) than the specified window size ({args.window}).')
        sys.exit(2)

    # Calculate rolling mean and std
    data['rolling_mean'] = data[price_column].rolling(window=args.window).mean()
    data['rolling_std'] = data[price_column].rolling(window=args.window).std()

    # Get the most recent row
    latest_row = data.iloc[-1]
    price = latest_row[price_column]
    mean = latest_row['rolling_mean']
    std = latest_row['rolling_std']

    # Classification
    if price > mean + args.z * std:
        classification = 'LONG'
    elif price < mean - args.z * std:
        classification = 'SHORT'
    else:
        classification = 'FLAT'

    print(f'Price: {price}, Mean: {mean}, Std: {std}, Classification: {classification}')


if __name__ == '__main__':
    try:
        main()
    except ModuleNotFoundError:
        print('Error: pandas is required but not installed. Please install it using `pip install pandas`.')
        sys.exit(2)