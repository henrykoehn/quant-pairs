using System.Diagnostics;
using System.Text.RegularExpressions;

namespace QuantDashboard.Services
{
    public class BacktestExecute
    {
        // Same rule the C++ side enforces: letters/digits plus '.' and '-' (e.g. BRK-B)
        private static readonly Regex TickerPattern = new(@"^[A-Z0-9.\-]{1,10}$");

        public async Task<string> RunAsync(string ticker1, string ticker2)
        {
            ticker1 = (ticker1 ?? "").Trim().ToUpperInvariant();
            ticker2 = (ticker2 ?? "").Trim().ToUpperInvariant();
            if (!TickerPattern.IsMatch(ticker1) || !TickerPattern.IsMatch(ticker2))
                return "Please enter two valid ticker symbols (e.g. KO and PEP).";

            var baseDir = AppContext.BaseDirectory;
            string backtesterExe = Path.Combine(baseDir, "pairs_backtester");
            string plotterPath = Path.Combine(baseDir, "plotter.py");

            try
            {
                // 1) Run the C++ backtester (it calls fetchData.py for the price data)
                var btInfo = new ProcessStartInfo(backtesterExe)
                {
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    WorkingDirectory = baseDir
                };
                btInfo.ArgumentList.Add(ticker1);
                btInfo.ArgumentList.Add(ticker2);
                using var bt = Process.Start(btInfo)
                    ?? throw new Exception("Could not start pairs_backtester");
                var btOutTask = bt.StandardOutput.ReadToEndAsync();
                var btErrTask = bt.StandardError.ReadToEndAsync();
                await bt.WaitForExitAsync();
                var btOut = await btOutTask;
                var btErr = await btErrTask;

                var lines = btOut.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
                if (bt.ExitCode != 0)
                {
                    var reason = lines.LastOrDefault()?.Trim() ?? btErr.Trim();
                    return $"Backtest failed: {reason}";
                }

                // 2) Pull out the "Total return" line
                var returnLine = lines
                    .FirstOrDefault(l => l.Trim().StartsWith("Total return", StringComparison.OrdinalIgnoreCase))
                    ?? lines.LastOrDefault()?.Trim() ?? "Backtest finished.";

                // 3) Regenerate the plot
                var plotInfo = new ProcessStartInfo("python3")
                {
                    RedirectStandardError = true,
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    WorkingDirectory = baseDir
                };
                plotInfo.ArgumentList.Add(plotterPath);
                using var plot = Process.Start(plotInfo)
                    ?? throw new Exception("Could not start plotter.py");
                var plotErr = await plot.StandardError.ReadToEndAsync();
                await plot.WaitForExitAsync();
                if (plot.ExitCode != 0)
                    Console.WriteLine($"[Plotter Warning] {plotErr.Trim()}");

                return $"{ticker1} / {ticker2}: {returnLine}";
            }
            catch (Exception ex)
            {
                Console.WriteLine($"[ERROR] {ex}");
                return $"Execution Error: {ex.Message}";
            }
        }
    }
}
