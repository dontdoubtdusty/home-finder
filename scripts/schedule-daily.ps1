# Adds (or updates) the Windows scheduled task that searches once a day.
#   powershell -ExecutionPolicy Bypass -File scripts\schedule-daily.ps1 [-At 09:00] [-Remove]
param([string]$At = "09:00", [switch]$Remove)
$ErrorActionPreference = "Stop"
$name = "Bebes Home Search daily"
if ($Remove) { Unregister-ScheduledTask -TaskName $name -Confirm:$false; Write-Host "Daily search removed."; return }

$root = Split-Path -Parent $PSScriptRoot
$python = (& py -c "import sys; print(sys.executable)").Trim()
$pythonw = Join-Path (Split-Path -Parent $python) "pythonw.exe"  # Python without a console window
if (-not (Test-Path $pythonw)) { throw "pythonw.exe not found next to $python" }

$action = New-ScheduledTaskAction -Execute $pythonw -Argument "-m homefinder daily" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At $At
# Tries again every 3 hours until 12 hours later. Once a search has worked that day,
# later tries don't use a RentCast request; they only show a pop-up that is still due.
$trigger.Repetition = (New-ScheduledTaskTrigger -Once -At $At -RepetitionInterval (New-TimeSpan -Hours 3) `
    -RepetitionDuration (New-TimeSpan -Hours 12)).Repetition
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings `
    -Description "Searches for rentals once a day and pops up new or changed matches." -Force | Out-Null
Write-Host "Daily search scheduled for $At."
