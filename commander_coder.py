import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Process a CSV file for rolling windows.')
    parser.add_argument('--file', type=str, help='Path to the input CSV file.')
    parser.add_argument('--input', type=str, help='Alias for --file.')
    parser.add_argument('--help', action='help', help='Show this help message and exit.')
    args = parser.parse_args()

    # Determine the file path
    file_path = args.file or args.input
    if not file_path:
        print('Error: You must provide a file path using --file or --input.')
        sys.exit(1)

    # Try to read the CSV file
    try:
        data = pd.read_csv(file_path)
    except ModuleNotFoundError:
        print('Error: pandas is not installed. Please install it to run this script.')
        sys.exit(1)
    except FileNotFoundError:
        print(f'Error: The file {file_path} does not exist.')
        sys.exit(1)
    except pd.errors.EmptyDataError:
        print('Error: The file is empty.')
        sys.exit(1)
    except pd.errors.ParserError:
        print('Error: The file could not be parsed. Please check the format.')
        sys.exit(1)

    # Check for sufficient rows
    if len(data) < 2:
        print('Error: The data must contain at least two rows for rolling windows.')
        sys.exit(1)

    # Example of processing data (rolling mean)
    rolling_mean = data.mean().rolling(window=2).mean()
    print(rolling_mean)


if __name__ == '__main__':
    main()