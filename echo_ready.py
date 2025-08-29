import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Print READY message with provided text.')
    parser.add_argument('--msg', required=True, help='Message to print.')
    parser.add_argument('--file', '--input', help='Path to the CSV file containing price data.', dest='file')
    args = parser.parse_args()

    if args.file:
        try:
            data = pd.read_csv(args.file)
        except FileNotFoundError:
            print(f'Error: The file {args.file} was not found.')
            sys.exit(2)
        except pd.errors.EmptyDataError:
            print('Error: The file is empty.')
            sys.exit(2)
        except pd.errors.ParserError:
            print('Error: The file could not be parsed.')
            sys.exit(2)
        except ModuleNotFoundError:
            print('Error: pandas is not installed. Please install it to proceed.')
            sys.exit(2)

        # Autodetect price/close column
        price_column = None
        common_headers = ['close', 'price', 'last']
        for header in common_headers:
            if header in data.columns:
                price_column = header
                break
        if price_column is None:
            # Fallback to the last numeric column
            numeric_cols = data.select_dtypes(include=['number']).columns
            if not numeric_cols.empty:
                price_column = numeric_cols[-1]

        if price_column is None:
            print('Error: No suitable price/close column found.')
            sys.exit(2)

        if len(data) < 2:
            print('Error: Insufficient rows in the data.')
            sys.exit(2)

        print(f'Using price column: {price_column}')

    print(f'READY: {args.msg}')


if __name__ == '__main__':
    main()