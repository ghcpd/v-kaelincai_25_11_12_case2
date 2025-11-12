# PowerShell equivalent to run_all.sh
Set-StrictMode -Version Latest
# Run Project A
Push-Location Project_A_PreImprove_Cart
& .\setup.sh
& .\run_tests.sh
Pop-Location
# Run Project B
Push-Location Project_B_PostImprove_Cart
& .\setup.sh
& .\run_tests.sh
Pop-Location
# Aggregate
New-Item -ItemType Directory -Force -Path results | Out-Null
Copy-Item Project_A_PreImprove_Cart\results\* results\ -ErrorAction SilentlyContinue
Copy-Item Project_B_PostImprove_Cart\results\* results\ -ErrorAction SilentlyContinue
Copy-Item Project_A_PreImprove_Cart\screenshots\* results\ -ErrorAction SilentlyContinue
Copy-Item Project_B_PostImprove_Cart\screenshots\* results\ -ErrorAction SilentlyContinue
# Generate compare report
python .\shared_artifacts\compare_results.py
Copy-Item shared_artifacts\compare_report.md results\compare_report.md -Force
Write-Output "Done. Results in results\ and shared_artifacts\compare_report.md"