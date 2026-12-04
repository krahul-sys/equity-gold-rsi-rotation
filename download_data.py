import os
import pandas as pd
import yfinance as yf


def download_etf_data(tickers, start_date="2017-01-01"):
    """Downloads daily historical data for given NSE tickers from Yahoo Finance

    and saves them to a specific folder on the Desktop.
    """
    # Dictionary to map standard names to Yahoo Finance NSE symbols
    ticker_mapping = {
        "NIFTYBEES": "NIFTYBEES.NS",
        "GOLDBEES": "GOLDBEES.NS",
    }

    # Your explicit folder path
    target_folder = r"C:\Users\Rahul K\Desktop\New folder"

    # Create the folder if it doesn't exist yet
    os.makedirs(target_folder, exist_ok=True)

    for name in tickers:
        symbol = ticker_mapping.get(name)
        if not symbol:
            print(f"Ticker symbol for {name} not found in mapping.")
            continue

        print(f"Downloading data for {name} ({symbol})...")

        try:
            # Fetch daily data
            df = yf.download(symbol, start=start_date, interval="1d")

            if df.empty:
                print(f"No data found for {name}. Please check the ticker.")
                continue

            # Clean up multi-level index columns if present in newer yfinance versions
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            # Reset index to make Date a column instead of the index
            df.reset_index(inplace=True)

            # Save directly into your new folder path
            file_path = os.path.join(target_folder, f"{name}_daily.csv")
            df.to_csv(file_path, index=False)
            print(f"Successfully saved {name} data to '{file_path}'")
            print(
                f"Data range: {df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}\n"
            )

        except Exception as e:
            print(f"Failed to download data for {name}. Error: {e}")


if __name__ == "__main__":
    # Define the ETFs to download
    target_etfs = ["NIFTYBEES", "GOLDBEES"]

    # Run the downloader starting from January 1, 2017
    download_etf_data(target_etfs, start_date="2017-01-01")