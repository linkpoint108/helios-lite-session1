import argparse
import pandas as pd
import os


def main():
    parser = argparse.ArgumentParser(description='Compute z-score and trend signals from a CSV file.')
    parser.add_argument('--file', '--input', required=True, help='Path to the input CSV file.')
    parser.add_argument('--window', type=int, default=20, help='Rolling window size for z-score calculation.')
    parser.add_argument('--z', type=float, default=2.0, help='Z-score threshold.')
    parser.add_argument('--ema-fast', type=int, default=12, help='Fast EMA period.')
    parser.add_argument('--ema-slow', type=int, default=26, help='Slow EMA period.')
    parser.add_argument('--adx-min', type=float, default=20, help='Minimum ADX value for trend signal.')
    parser.add_argument('--w-z', type=float, default=0.5, help='Weight for z-score signal.')
    parser.add_argument('--w-trend', type=float, default=0.5, help='Weight for trend signal.')
    parser.add_argument('--close-col', help='Optional column name for close prices.')
    args = parser.parse_args()

    try:
        df = pd.read_csv(args.file)
    except FileNotFoundError:
        print(f'Error: The file {args.file} was not found.')
        return
    except pd.errors.EmptyDataError:
        print('Error: The file is empty.')
        return
    except pd.errors.ParserError:
        print('Error: The file could not be parsed.')
        return

    # Autodetect close column
    close_col = args.close_col or next((col for col in ['close', 'price', 'last'] if col in df.columns), df.select_dtypes(include='number').columns[-1])

    if close_col not in df.columns:
        print(f'Error: The specified close column "{close_col}" does not exist in the data.')
        return

    df[close_col] = pd.to_numeric(df[close_col], errors='coerce')
    df.dropna(subset=[close_col], inplace=True)

    if len(df) < args.window:
        print(f'Error: Not enough data points for the specified rolling window of {args.window}.')
        return

    roll_mean = df[close_col].rolling(window=args.window).mean()
    roll_std = df[close_col].rolling(window=args.window).std(ddof=0)
    last_price = df[close_col].iloc[-1]
    last_roll_mean = roll_mean.iloc[-1]
    last_roll_std = roll_std.iloc[-1]

    last_z = (last_price - last_roll_mean) / last_roll_std if last_roll_std != 0 else float('nan')
    z_signal = 'FLAT'
    if last_price > last_roll_mean + args.z * last_roll_std:
        z_signal = 'LONG'
    elif last_price < last_roll_mean - args.z * last_roll_std:
        z_signal = 'SHORT'

    # Trend calculation
    ema_fast = df[close_col].ewm(span=args.ema_fast, adjust=False).mean()
    ema_slow = df[close_col].ewm(span=args.ema_slow, adjust=False).mean()
    ema_fast_last = ema_fast.iloc[-1]
    ema_slow_last = ema_slow.iloc[-1]

    adx = None
    if 'high' in df.columns and 'low' in df.columns and 'close' in df.columns:
        adx = compute_adx(df['high'], df['low'], df[close_col])  # Placeholder for ADX calculation
    else:
        print('Warning: ADX calculation is not possible without high, low, and close columns.')

    trend_signal = 'FLAT'
    if ema_fast_last > ema_slow_last and (adx is None or adx >= args.adx_min):
        trend_signal = 'LONG'
    elif ema_fast_last < ema_slow_last and (adx is None or adx >= args.adx_min):
        trend_signal = 'SHORT'

    # Map signals to numeric values
    signal_map = {'LONG': 1, 'FLAT': 0, 'SHORT': -1}
    A = signal_map[z_signal]
    B = signal_map[trend_signal]
    score = args.w_z * A + args.w_trend * B

    # Print summary
    adx_value = adx if adx is not None else 'NA'
    print(f'Summary:\nLast Price: {last_price}\nRolling Mean: {last_roll_mean}\nRolling Std: {last_roll_std}\nZ-Score: {last_z}\nEMA Fast: {ema_fast_last}\nEMA Slow: {ema_slow_last}\nADX: {adx_value}\nZ-Signal: {z_signal}\nTrend-Signal: {trend_signal}\nWeights: w_z={args.w_z}, w_trend={args.w_trend}\nScore: {score}\nDecision: {"LONG" if score > 0 else "SHORT" if score < 0 else "FLAT"}')


def compute_adx(high, low, close):
    # Placeholder for ADX calculation logic
    return 25  # Dummy value for ADX


if __name__ == '__main__':
    try:
        import pandas
    except ImportError:
        print('Error: pandas is not installed. Please install it to run this script.')
        exit(1)
    main()