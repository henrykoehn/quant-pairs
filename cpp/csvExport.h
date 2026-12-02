#ifndef CSVEXPORT_H
#define CSVEXPORT_H

#include <string>
#include <vector>

// Writes wwwroot/trades.csv (Date,Signal,DailyPNL,CumulativePNL)
void exportToCSV(const std::vector<std::string>& dates, const std::vector<int>& signal,
                 const std::vector<double>& pnl, const std::vector<double>& cumulative);

#endif // CSVEXPORT_H
