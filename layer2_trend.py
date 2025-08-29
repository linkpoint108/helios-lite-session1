import argparse
import pandas as pd
import sys


def main():
    parser = argparse.ArgumentParser(description='Analyze OHLC or price data for trend detection using EMA crossover and optional ADX filter.')
    parser.add_argument('--file', '--input', required=True, help='Path to the CSV file containing OHLC or price data.')
    parser.add_argument('--ema-fast', type=int, default=12, help='Period for the fast EMA (default: 12).')
    parser.add_argument('--ema-slow', type=int, default=26, help='Period for the slow EMA (default: 26).')
    parser.add_argument('--adx-min', type=int, default=20, help='Minimum ADX value to consider (default: 20).')
    parser.add_argument('--window', type=int, default=50, help='Minimum number of rows required (default: 50).')
    parser.add_argument('--close-col', type=str, help='Explicit column name for close prices.')
    args = parser.parse_args()

    try:
        df = pd.read_csv(args.file)
    except FileNotFoundError:
        print(f'Error: The file {args.file} was not found. Please check the path and try again.')
        sys.exit(2)
    except pd.errors.EmptyDataError:
        print('Error: The file is empty. Please provide a valid CSV file.')
        sys.exit(2)

    if len(df) < args.window:
        print(f'Error: The data contains only {len(df)} rows, but at least {args.window} rows are required.');
        sys.exit(2)

    close_col = args.close_col
    if close_col is None:
        possible_cols = ['close', 'price', 'last']
        close_col = next((col for col in possible_cols if col in df.columns), df.select_dtypes(include='number').columns[-1])

    if close_col not in df.columns:
        print(f'Error: The specified close column "{close_col}" does not exist in the data.')
        sys.exit(2)

    df['EMA_fast'] = df[close_col].ewm(span=args.ema_fast, adjust=False).mean()
    df['EMA_slow'] = df[close_col].ewm(span=args.ema_slow, adjust=False).mean()

    if 'high' in df.columns and 'low' in df.columns:
        df['ADX'] = compute_adx(df['high'], df['low'], df[close_col])
        adx_value = df['ADX'].iloc[-1]
    else:
        print('Warning: ADX unavailable - proceeding without ADX.');
        adx_value = None

    last_close = df[close_col].iloc[-1]
    ema_fast = df['EMA_fast'].iloc[-1]
    ema_slow = df['EMA_slow'].iloc[-1]

    if ema_fast > ema_slow and (adx_value is None or adx_value >= args.adx_min):
        decision = 'LONG'
    elif ema_fast < ema_slow and (adx_value is None or adx_value >= args.adx_min):
        decision = 'SHORT'
    else:
        decision = 'FLAT'

    print(f'Last Close: {last_close}, EMA Fast: {ema_fast}, EMA Slow: {ema_slow}, ADX: {adx_value if adx_value is not None else "NA"}, Decision: {decision}')


def compute_adx(high, low, close):
    # Placeholder for ADX calculation logic
    return pd.Series([None] * len(high))  # Replace with actual ADX calculation


if __name__ == '__main__':
    try:
        main()
    except ModuleNotFoundError:
        print('Error: pandas module is not installed. Please install it using `pip install pandas`.')
        sys.exit(2)