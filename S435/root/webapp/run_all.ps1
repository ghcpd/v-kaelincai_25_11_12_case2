# PowerShell wrapper for running all tests and generating compare report
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

./run_tests.ps1

$pre = 'results/results_pre.json'
$post = 'results/results_post.json'

$md = @()
$md += '# Compare Report'
$md += ''
$md += '## Summary'
if (Test-Path $pre) { $md += '* Pre test results exist.*' }
if (Test-Path $post) { $md += '* Post test results exist.*' }
$md += ''
$md += '## Visual Evidence'
if (Test-Path 'results/screenshot_pre_initial.png') { $md += '### Pre: initial' ; $md += '![pre](results/screenshot_pre_initial.png)' }
if (Test-Path 'results/screenshot_post_initial.png') { $md += '### Post: initial' ; $md += '![post](results/screenshot_post_initial.png)' }

$md | Out-File -FilePath compare_report.md -Encoding utf8
Write-Output 'compare_report.md generated'
