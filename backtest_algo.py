import os
import numpy as np
import pandas as pd


def calculate_rsi(series, period=14):
    """Calculates standard 14-period daily RSI."""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

    # Avoid division by zero
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)  # Default neutral value if insufficient data


def load_and_prepare_data(file_path):
    """Loads CSV, calculates indicators, and extracts the last working day of each week."""
    df = pd.read_csv(file_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df.sort_values("Date", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # 1. 40-Day Momentum: Price today divided by price 40 days ago
    df["Momentum_40"] = df["Close"] / df["Close"].shift(40)

    # 2. 14-period daily RSI
    df["RSI_14"] = calculate_rsi(df["Close"], period=14)

    # Find the last trading day of each week (handles Friday holidays naturally)
    df["Year"] = df["Date"].dt.isocalendar().year
    df["Week"] = df["Date"].dt.isocalendar().week
    weekly_df = df.groupby(["Year", "Week"]).last().reset_index()

    return df, weekly_df


def run_backtest(data_dir):
    # Load and clean data
    nifty_daily, nifty_weekly = load_and_prepare_data(
        os.path.join(data_dir, "NIFTYBEES_daily.csv")
    )
    gold_daily, gold_weekly = load_and_prepare_data(
        os.path.join(data_dir, "GOLDBEES_daily.csv")
    )

    # Merge weekly datasets to evaluate side-by-side
    merged_weekly = pd.merge(
        nifty_weekly[
            ["Date", "Year", "Week", "Close", "Momentum_40", "RSI_14"]
        ],
        gold_weekly[["Year", "Week", "Close", "Momentum_40", "RSI_14"]],
        on=["Year", "Week"],
        suffixes=("_NIFTY", "_GOLD"),
    ).sort_values("Date")

    # Backtest State Variables
    current_asset = "NIFTYBEES"  # Start by allocating to NIFTYBEES
    buy_date = merged_weekly.iloc[0]["Date"]
    buy_price = merged_weekly.iloc[0]["Close_NIFTY"]

    trades = []
    strategy_returns = []

    print("--- Running Backtest ---")

    for i in range(1, len(merged_weekly)):
        row = merged_weekly.iloc[i]

        # Determine weekly winner based on 40-day momentum
        if (
            pd.isna(row["Momentum_40_NIFTY"])
            or pd.isna(row["Momentum_40_GOLD"])
        ):
            continue

        if row["Momentum_40_NIFTY"] > row["Momentum_40_GOLD"]:
            winner = "NIFTYBEES"
            winner_rsi = row["RSI_14_NIFTY"]
        else:
            winner = "GOLDBEES"
            winner_rsi = row["RSI_14_GOLD"]

        # Action logic
        target_asset = current_asset  # Default to staying in place
        if winner != current_asset and winner_rsi > 55:
            target_asset = winner

        # If a switch happens, compute returns, taxes, and fees
        if target_asset != current_asset:
            sell_date = row["Date"]
            if current_asset == "NIFTYBEES":
                sell_price = row["Close_NIFTY"]
            else:
                sell_price = row["Close_GOLD"]

            # Calculate raw gross return
            gross_return = (sell_price / buy_price) - 1

            # 5. Transaction costs: 0.2% buy + 0.2% sell = 0.4% total friction
            friction = 0.004
            net_return = gross_return - friction

            # 6. Apply Tax on gains (if profitable)
            if net_return > 0:
                holding_days = (sell_date - buy_date).days
                # LTCG if held for more than 365 days, otherwise STCG
                tax_rate = 0.125 if holding_days > 365 else 0.20
                tax_amount = net_return * tax_rate
                net_return -= tax_amount

            trades.append(
                {
                    "From Asset": current_asset,
                    "To Asset": target_asset,
                    "Buy Date": buy_date.strftime("%Y-%m-%d"),
                    "Sell Date": sell_date.strftime("%Y-%m-%d"),
                    "Holding Days": holding_days,
                    "Net Return (%)": round(net_return * 100, 2),
                }
            )

            # Update state for the new asset setup
            current_asset = target_asset
            buy_date = sell_date
            buy_price = (
                row["Close_GOLD"]
                if target_asset == "GOLDBEES"
                else row["Close_NIFTY"]
            )

    # Print out summary log of switches
    trade_df = pd.DataFrame(trades)
    if not trade_df.empty:
        print("\n=== ASSET SWITCHING LOG ===")
        print(trade_df.to_string(index=False))

        # Performance summary metrics
        print("\n=== STRATEGY PERFORMANCE SUMMARY ===")
        total_switches = len(trade_df)
        winning_switches = len(trade_df[trade_df["Net Return (%)"] > 0])
        print(f"Total Portfolio Switches: {total_switches}")
        print(
            f"Profitable Switches: {winning_switches} ({round(winning_switches/total_switches*100, 2)}%)"
        )
    else:
        print("\nNo asset switches occurred under these condition limits.")


if __name__ == "__main__":
    # Point to the folder where you saved your CSVs
    data_directory = r"C:\Users\Rahul K\Desktop\New folder"
    run_backtest(data_directory)