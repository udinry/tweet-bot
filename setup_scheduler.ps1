# Run once to register two daily Task Scheduler jobs.
# Assumes machine timezone is IST (UTC+5:30).
# Posts at 12:00 PM and 8:00 PM IST every day.

$python  = (Get-Command python).Source
$script  = Join-Path $PSScriptRoot "tweet_bot.py"
$logDir  = Join-Path $PSScriptRoot "logs"

if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }

function Register-TweetTask {
    param([string]$Name, [string]$Hour, [string]$Minute)

    $action  = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $PSScriptRoot
    $trigger = New-ScheduledTaskTrigger -Daily -At "$($Hour):$($Minute)"
    $settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -StartWhenAvailable

    Register-ScheduledTask `
        -TaskName  $Name `
        -Action    $action `
        -Trigger   $trigger `
        -Settings  $settings `
        -RunLevel  Highest `
        -Force | Out-Null

    Write-Host "Registered: $Name at $Hour`:$Minute IST"
}

Register-TweetTask -Name "TweetBot-Noon"    -Hour "12" -Minute "00"
Register-TweetTask -Name "TweetBot-Evening" -Hour "20" -Minute "00"

Write-Host ""
Write-Host "Done. Verify with: Get-ScheduledTask -TaskName 'TweetBot-*'"
Write-Host "Logs will be written to: $logDir"
Write-Host ""
Write-Host "NOTE: stdout/stderr from tweet_bot.py are not captured by Task Scheduler by default."
Write-Host "To capture logs, edit the action argument to:"
Write-Host "  `"$script`" >> `"$logDir\tweet_bot.log`" 2>&1"
