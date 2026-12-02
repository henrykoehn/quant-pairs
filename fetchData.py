#!/usr/bin/env python3
"""Fetch 5 years of daily closes for each ticker into data/<TICKER>.csv.

If AZURE_STORAGE_CONNECTION_STRING is set, Azure Blob Storage is used as a
shared cache: download the CSV if it's there, otherwise pull from Yahoo
Finance and upload it. Without it, data comes straight from Yahoo Finance.
"""
import os
import sys

import yfinance as yf

BLOB_CONTAINER = "tickers-data"
LOCAL_DATA_DIR = "data"

os.makedirs(LOCAL_DATA_DIR, exist_ok=True)

conn_str = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
container_client = None
if conn_str:
    from azure.storage.blob import BlobServiceClient

    svc_client = BlobServiceClient.from_connection_string(conn_str)
    container_client = svc_client.get_container_client(BLOB_CONTAINER)


def scrape(ticker: str) -> str:
    """Pull from Yahoo Finance and save the CSV locally."""
    csv_path = os.path.join(LOCAL_DATA_DIR, f"{ticker}.csv")
    print(f"Scraping {ticker}…")
    df = yf.Ticker(ticker).history(period="5y")[["Close"]].reset_index()
    if df.empty:
        raise SystemExit(f"No price data returned for {ticker}")
    df.to_csv(csv_path, index=False)
    print(f"Saved {csv_path}")
    return csv_path


def fetch(ticker: str):
    """Download the CSV from the blob cache if present, else scrape (and upload)."""
    if container_client is None:
        scrape(ticker)
        return

    from azure.core.exceptions import ResourceNotFoundError

    local_path = os.path.join(LOCAL_DATA_DIR, f"{ticker}.csv")
    blob_client = container_client.get_blob_client(f"{ticker}.csv")
    try:
        print(f"Downloading {ticker}.csv…")
        with open(local_path, "wb") as f:
            f.write(blob_client.download_blob().readall())
        print(f"Downloaded to {local_path}")
    except ResourceNotFoundError:
        print(f"{ticker}.csv not in blob cache; scraping now.")
        csv_path = scrape(ticker)
        with open(csv_path, "rb") as f:
            blob_client.upload_blob(f, overwrite=True)
        print(f"Uploaded {ticker}.csv")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 fetchData.py TICKER1 [TICKER2 …]")
        sys.exit(1)
    for tk in sys.argv[1:]:
        fetch(tk.upper())
