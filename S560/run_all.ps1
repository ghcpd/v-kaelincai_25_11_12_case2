$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $root
Write-Output "Running Project A Pre-Improve tests..."
Set-Location "$root\Project_A_PreImprove_Cart"
.\run_tests.ps1

Write-Output "Running Project B Post-Improve tests..."
Set-Location "$root\Project_B_PostImprove_Cart"
.\run_tests.ps1

# Aggregate
Set-Location $root
mkdir results -Force | Out-Null
Copy-Item Project_A_PreImprove_Cart\results\results_pre.json results\results_pre.json -Force -ErrorAction SilentlyContinue
Copy-Item Project_B_PostImprove_Cart\results\results_post.json results\results_post.json -Force -ErrorAction SilentlyContinue

mkdir results\screenshots -Force | Out-Null
Copy-Item Project_A_PreImprove_Cart\screenshots\* results\screenshots\ -Force -ErrorAction SilentlyContinue
Copy-Item Project_B_PostImprove_Cart\screenshots\* results\screenshots\ -Force -ErrorAction SilentlyContinue

Write-Output "Generating compare report..."
python scripts\generate_compare_report.py
Write-Output "Done. Compare report at results\compare_report.md"
