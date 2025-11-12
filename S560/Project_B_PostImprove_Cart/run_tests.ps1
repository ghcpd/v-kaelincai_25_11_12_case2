$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $root
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
npx playwright install
Start-Process -FilePath python -ArgumentList 'server/server_post.py' -RedirectStandardOutput 'logs/log_post.txt' -NoNewWindow
Start-Sleep -Seconds 1
pytest -q --disable-warnings --maxfail=1 > logs/test_post_run.txt
Get-Process -Name python | Stop-Process -Force
Write-Output "Project B tests complete. Results: results/results_post.json"
