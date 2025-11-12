#!/usr/bin/env bash
set -e
# Run Project A
pushd Project_A_PreImprove_Cart
./run_tests.sh
popd
# Run Project B
pushd Project_B_PostImprove_Cart
./run_tests.sh
popd
# Aggregate results
python compare_results.py
