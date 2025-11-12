#!/usr/bin/env bash
set -e
# Run setup and tests for Project A
pushd Project_A_PreImprove_Cart
./setup.sh || true
./run_tests.sh || true
popd

# Run setup and tests for Project B
pushd Project_B_PostImprove_Cart
./setup.sh || true
./run_tests.sh || true
popd

# Aggregate results
mkdir -p results
cp Project_A_PreImprove_Cart/results/* results/ || true
cp Project_B_PostImprove_Cart/results/* results/ || true
cp Project_A_PreImprove_Cart/screenshots/* results/ || true
cp Project_B_PostImprove_Cart/screenshots/* results/ || true

# Generate compare report
python shared_artifacts/compare_results.py

# Copy report to results folder
cp shared_artifacts/compare_report.md results/compare_report.md || true

echo "Done. Results aggregated in results/ and shared_artifacts/compare_report.md"