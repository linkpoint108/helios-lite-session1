import argparse
import pandas as pd
import sys


def main(file_path):
    try:
        data = pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        sys.exit(1)
    except pd.errors.EmptyDataError:
        print("Error: The file is empty.")
        sys.exit(1)
    except pd.errors.ParserError:
        print("Error: The file could not be parsed.")
        sys.exit(1)

    if 'value' not in data.columns:
        print("Error: The required column 'value' is missing.")
        sys.exit(1)

    if len(data) < 3:
        print("Error: Not enough rows for rolling window analysis (need at least 3).")
        sys.exit(1)

    # Perform rolling window analysis
    data['rolling_mean'] = data['value'].rolling(window=3).mean()
    print(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Perform rolling window analysis on a CSV file.')
    parser.add_argument('--file', type=str, help='Path to the input CSV file.')
    parser.add_argument('--input', type=str, help='Path to the input CSV file (alias for --file).')
    parser.add_argument('--help', action='help', help='Show this help message and exit.')
    args = parser.parse_args()

    file_path = args.file or args.input

    if not file_path:
        print("Error: You must provide a file path using --file or --input.")
        sys.exit(1)

    try:
        main(file_path)
    except ModuleNotFoundError:
        print("Error: pandas is not installed. Please install it using 'pip install pandas'.")
        sys.exit(1)