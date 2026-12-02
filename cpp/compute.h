#ifndef COMPUTE_H
#define COMPUTE_H

#include <vector>

// Mean of data[start, start + window)
double mean(const std::vector<double>& data, int start, int window);

// Population standard deviation of data[start, start + window) around meanVal
double stdDev(const std::vector<double>& data, int start, int window, double meanVal);

#endif // COMPUTE_H
