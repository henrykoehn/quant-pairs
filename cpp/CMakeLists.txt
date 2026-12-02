cmake_minimum_required(VERSION 3.16)
project(pairs_backtester CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(pairs_backtester
        main.cpp
        compute.cpp
        dataScraper.cpp
        csvExport.cpp
)

# Fully static binary so it runs unchanged in the slim runtime image
target_link_options(pairs_backtester PRIVATE -static)
