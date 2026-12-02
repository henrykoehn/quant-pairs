#include "dataScraper.h"
#include <iostream>
#include <cstdlib>

using namespace std;

int dataScrape(const string& ticker1, const string& ticker2)
{
    // fetchData.py sits next to the binary in the working directory
    // (/app in the container). Tickers are validated by main() before
    // they get here, since this goes through the shell.
    string cmd = "python3 fetchData.py " + ticker1 + " " + ticker2;
    int result = system(cmd.c_str());
    if (result != 0) {
        cout << "Failed to run fetchData.py, exit code " << result << "\n";
    }
    return result;
}
