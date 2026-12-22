#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -ffast-math -fopenmp -Wall -Wextra air.cpp -o ../bin/airpass
