import os
import numpy as np
import pandas as pd


def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return (100 - (100 / (1 + rs))).fillna(50)


def analyze_current_status(data_dir):
    # Load daily data files
    nifty = pd.read_csv(os.path.join(data_dir, "NIFTYBEES_daily.csv"))
    gold = pd.read_csv(os.path.join(data_dir, "GOLDBEES_daily.csv"))

    for df in [nifty, gold]:
        df["Date"] = pd.to_datetime(df["Date"])
        df.sort_values("Date", inplace=True)
        # Calculate strategy metrics
        df["Momentum_40"] = df["Close"] / df["Close"].shift(40)
        df["RSI_14"] = calculate_rsi(df["Close"], period=14)

    # Get the absolute latest available data row
    latest_nifty = nifty.iloc[-1]
    latest_gold = gold.iloc[-1]

    print(f"=== STRATEGY ANALYSIS AS OF {latest_nifty['Date'].strftime('%Y-%m-%d')} ===")
    print(
        f"NIFTYBEES: Close = {latest_nifty['Close']:.2f} | 40d Momentum = {latest_nifty['Momentum_40']:.3f} | 14d RSI = {latest_nifty['RSI_14']:.1f}"
    )
    print(
        f"GOLDBEES:  Close = {latest_gold['Close']:.2f}  | 40d Momentum = {latest_gold['Momentum_40']:.3f}  | 14d RSI = {latest_gold['RSI_14']:.1f}"
    )
    print("=" * 50)

    # Strategy Evaluation Logic
    if latest_nifty["Momentum_40"] > latest_gold["Momentum_40"]:
        winner = "NIFTYBEES"
        winner_rsi = latest_nifty["RSI_14"]
    else:
        winner = "GOLDBEES"
        winner_rsi = latest_gold["RSI_14"]

    print(f"Weekly Momentum Winner: {winner}")
    print(f"Winner's RSI: {winner_rsi:.1f} (Threshold needed: > 55)")

    if winner_rsi > 55:
        print(f"\n👉 STRATEGY ACTION: Invest / Switch allocation into **{winner}**.")
    else:
        print(
            f"\n👉 STRATEGY ACTION: RSI is {winner_rsi:.1f} (under 55). Do NOT switch. Remain in your currently invested ETF."
        )


if __name__ == "__main__":
    data_directory = r"C:\Users\Rahul K\Desktop\New folder"
    analyze_current_status(data_directory)