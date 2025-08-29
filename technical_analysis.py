import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Perform technical analysis on stock data.')
    parser.add_argument('--file', '--input', required=True, help='Path to the input CSV file.')
    parser.add_argument('--close-col', help='Specify the column name for closing prices.')
    parser.add_argument('--window', type=int, default=20, help='Window size for moving averages.')
    parser.add_argument('--z', type=float, default=2.0, help='Z-score threshold for alerts.')
    parser.add_argument('--ema-fast', type=int, default=12, help='Fast EMA period.')
    parser.add_argument('--ema-slow', type=int, default=26, help='Slow EMA period.')
    parser.add_argument('--w-z', type=float, default=0.5, help='Weight for Z-score.')
    parser.add_argument('--w-trend', type=float, default=0.5, help='Weight for trend.')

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
    except ModuleNotFoundError:
        print('Error: pandas is not installed. Please install it using `pip install pandas`.')
        sys.exit(2)

    # Autodetect close column if not specified
    if args.close_col:
        close_col = args.close_col
    else:
        possible_cols = ['close', 'price', 'last']
        close_col = None
        for col in possible_cols:
            if col in df.columns:
                close_col = col
                break
        if close_col is None:
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if numeric_cols:
                close_col = numeric_cols[-1]  # Last numeric column
            else:
                print('Error: No suitable close column found.')
                sys.exit(2)

    if len(df) < args.window:
        print('Error: Insufficient data for the specified window size.')
        sys.exit(2)

    # Example calculations (to be replaced with actual analysis)
    df['EMA_Fast'] = df[close_col].ewm(span=args.ema_fast, adjust=False).mean()
    df['EMA_Slow'] = df[close_col].ewm(span=args.ema_slow, adjust=False).mean()

    print(f'Calculated EMA Fast: {df["EMA_Fast"].tail()}')
    print(f'Calculated EMA Slow: {df["EMA_Slow"].tail()}')


if __name__ == '__main__':
    main()