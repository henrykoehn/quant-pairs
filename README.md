# quant-pairs

A pairs-trading backtester: a **C++** engine computes the trading signal and P&L, **Python** fetches price data and plots the results, and a **Blazor Server** (C# / .NET) dashboard lets you pick two tickers and run a backtest from the browser. Everything ships as one multi-stage Docker image.

![Dashboard running a V / MA backtest](docs/dashboard.png)

## How it works

```
Blazor dashboard (C#)
  └─ BacktestExecute ──► pairs_backtester (C++)
                            ├─ fetchData.py ──► Yahoo Finance (optionally cached in Azure Blob Storage)
                            └─ writes wwwroot/trades.csv
                     ──► plotter.py ──► wwwroot/images/strategy_performance.png
```

| Component | Role |
|---|---|
| `cpp/` | Loads both price series, aligns them on common trading dates, computes the spread, rolling z-bands, signals and daily/cumulative P&L, and exports `trades.csv`. |
| `fetchData.py` | Pulls 5 years of daily closes per ticker from Yahoo Finance. If `AZURE_STORAGE_CONNECTION_STRING` is set, it uses an Azure Blob container as a shared cache (download if present, otherwise scrape and upload). |
| `plotter/plotter.py` | Plots cumulative P&L with long and short entry markers. |
| `QuantDashboard/` | Blazor Server UI. Validates the tickers, runs the backtester and plotter as subprocesses, and shows the return and chart. |
| `Dockerfile` | Three stages: builds a static C++ binary on Debian, publishes the Blazor app with the .NET SDK, then assembles both with Python into the ASP.NET runtime image. |

### Strategy

Mean reversion on the price spread between two historically related stocks:

1. `spread[t] = close1[t] − close2[t]`
2. Over the previous 20 trading days, compute the spread's mean `μ` and standard deviation `σ`.
3. **Signal:** short the spread (sell stock 1, buy stock 2) when `spread > μ + 2σ`; go long the spread when `spread < μ − 2σ`; otherwise stay flat.
4. **P&L:** the signal from day `t−1` earns day `t`'s return difference, so there is no look-ahead: `±(r1 − r2)`.

## Results

5 years of daily data ending Dec 2026, equal-weighted legs, no transaction costs:

| Pair | Total return |
|---|---|
| V / MA | +0.5% |
| KO / PEP | −13.5% |
| XOM / CVX | −15.5% |

This simple version **doesn't make money**, and that's the main finding. Comparing raw price differences assumes the two stocks move one-for-one in dollar terms, which pairs like KO/PEP don't. And because a position only lasts while the spread stays outside the band, the strategy often exits before the spread reverts.

### What I'd change next

- Estimate a **hedge ratio** (rolling OLS of one price on the other) and trade `log(p1) − β·log(p2)` instead of the raw difference.
- Test pairs for **cointegration** (Engle–Granger / ADF) before trading them.
- **Hold** positions until the z-score crosses back toward 0, rather than exiting once the spread is back inside the band.
- Add **transaction costs**, and report Sharpe ratio and max drawdown, not just total return.

## Running it

### Docker (full dashboard)

```bash
docker build -t quant-pairs .
docker run --rm -p 8080:80 quant-pairs
# open http://localhost:8080 and try V / MA
```

To use the Azure Blob cache, add `-e AZURE_STORAGE_CONNECTION_STRING=...`. Without it, data comes straight from Yahoo Finance.

### Command line

```bash
pip install -r requirements.txt
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Release && cmake --build cpp/build

# run from the repo root: fetches data/ and writes wwwroot/trades.csv
./cpp/build/pairs_backtester KO PEP
python3 plotter/plotter.py     # writes wwwroot/images/strategy_performance.png
```

## Tech

C++17 · CMake · Python (pandas, yfinance, matplotlib) · C# / .NET 10 Blazor Server · Azure Blob Storage · Docker
