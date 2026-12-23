# Shows one Windows notification. Called by popup.py, which passes the notification's
# XML and icon path in environment variables (so no text is ever read as a command).
$ErrorActionPreference = "Stop"
$id = "BebesHomeSearch"
# Windows needs a registered name to show notifications under; this sets it for this user.
$key = "HKCU:\Software\Classes\AppUserModelId\$id"
if (-not (Test-Path $key)) { New-Item $key -Force | Out-Null }
Set-ItemProperty $key DisplayName "Bebe's Home Search"
Set-ItemProperty $key IconUri $env:HF_TOAST_ICON
[void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
[void][Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml($env:HF_TOAST_XML)
$notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($id)
$notifier.Show((New-Object Windows.UI.Notifications.ToastNotification $xml))
if ("$($notifier.Setting)" -ne "Enabled") { throw "Windows notifications are turned off ($($notifier.Setting))" }
