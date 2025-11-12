# PowerShell script to run tests - Windows
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

# Create venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install

Start-Process -NoNewWindow -FilePath python -ArgumentList 'server/app.py' -RedirectStandardOutput 'results\log_server.txt' -RedirectStandardError 'results\log_server_err.txt'
Start-Process -NoNewWindow -FilePath python -ArgumentList '-m http.server 3000' -RedirectStandardOutput 'results\log_static.txt' -RedirectStandardError 'results\log_static_err.txt'

Start-Sleep -Seconds 1

pytest -q python/tests/test_calc.py > results\log_unit_tests.txt
python -u python/tests/e2e_pre.py > results\log_pre.txt
python -u python/tests/e2e_post.py > results\log_post.txt

Write-Output "Tests finished. See results folder."