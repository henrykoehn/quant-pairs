import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

# Run from the same working directory as pairs_backtester (/app in the
# container), which writes wwwroot/trades.csv
base_dir = os.getcwd()
trades_path = os.path.join(base_dir, "wwwroot", "trades.csv")
df = pd.read_csv(trades_path)
# yfinance dates carry a UTC offset that flips at DST (-05:00/-04:00); parse as
# UTC so pandas gets real datetimes instead of strings (one x-tick per row)
df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.tz_localize(None)
df = df.set_index("Date")

plt.figure(figsize=(12, 6))
plt.plot(df.index, df["CumulativePNL"], label="Cumulative P&L")

buy  = df[df["Signal"] == 1]
sell = df[df["Signal"] == -1]
plt.scatter(buy.index,  buy["CumulativePNL"],  marker="^", color='green', label="Long Entry")
plt.scatter(sell.index, sell["CumulativePNL"], marker="v", color='red', label="Short Entry")

plt.gca().yaxis.set_major_formatter(PercentFormatter(1.0))
plt.ylabel("Cumulative Return")
plt.title("Strategy Cumulative P&L and Trades")
plt.legend()
plt.tight_layout()

# Save inside wwwroot so the Blazor site can serve it
outdir = os.path.join(base_dir, "wwwroot", "images")
os.makedirs(outdir, exist_ok=True)
plt.savefig(os.path.join(outdir, "strategy_performance.png"), dpi=150)
