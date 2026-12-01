# Read-only setup check for the SO101 -> GoFa leader script.
# Writes setup_report.txt next to this file. Changes nothing.
$out = Join-Path $PSScriptRoot "setup_report.txt"
"" | Out-File -FilePath $out -Encoding utf8
function W($t) { $t | Out-File -FilePath $out -Append -Encoding utf8 }

W "== time: $(Get-Date)"
Set-Location (Join-Path $PSScriptRoot "..\src")

W "`n== 1. selftest with py (Python 3.14 + numpy)"
try { W ((& py main.py --selftest 2>&1) | Out-String) } catch { W "ERROR: $_" }

W "`n== 2. USB serial / COM ports"
try {
    $p = Get-CimInstance Win32_PnPEntity | Where-Object { $_.Name -match 'COM\d+' }
    if ($p) { $p | ForEach-Object { W ("{0} | {1} | {2}" -f $_.Name, $_.Manufacturer, $_.PNPDeviceID) } } else { W "no COM ports found (leader not plugged in?)" }
} catch { W "ERROR: $_" }

W "`n== 3. LeRobot calibration files"
$cal = Join-Path $env:USERPROFILE ".cache\huggingface\lerobot\calibration"
if (Test-Path $cal) { Get-ChildItem $cal -Recurse -File | ForEach-Object { W $_.FullName } } else { W "folder not found: $cal" }

W "`n== 4. Python interpreters and what they have installed"
$cands = New-Object System.Collections.Generic.List[string]
try { (& py -0p 2>&1) | ForEach-Object { $s = "$_"; if ($s -match '([A-Za-z]:\\[^\s]*python\.exe)') { $cands.Add($Matches[1]) } } } catch {}
try { (& where.exe python 2>$null) | ForEach-Object { if ($_ -and ($_ -notmatch 'WindowsApps')) { $cands.Add($_) } } } catch {}
if (Get-Command conda -ErrorAction SilentlyContinue) {
    W "conda found:"
    $envs = & conda env list 2>&1
    W ($envs | Out-String)
    $envs | ForEach-Object { if ($_ -notmatch '^\s*#' -and $_.Trim()) { $path = ($_.Trim() -split '\s+')[-1]; $exe = Join-Path $path "python.exe"; if (Test-Path $exe) { $cands.Add($exe) } } }
}
foreach ($exe in ($cands | Select-Object -Unique)) {
    W "-- $exe"
    try {
        $code = "import sys, importlib.util as u; print(sys.version.split()[0], [n for n in ('lerobot','ABBRobotEGM','pynput','numpy','serial','scservo_sdk') if u.find_spec(n)])"
        W ((& $exe -c $code 2>&1) | Out-String)
    } catch { W "ERROR: $_" }
}
$lr = Get-Command lerobot-teleoperate -ErrorAction SilentlyContinue
if ($lr) { W "lerobot-teleoperate at: $($lr.Source)" } else { W "lerobot-teleoperate not on PATH (maybe inside a conda/venv env)" }

W "`n== 5. Last LeRobot lines from PowerShell history (shows port and id you used)"
try {
    $h = (Get-PSReadLineOption).HistorySavePath
    if (Test-Path $h) { Select-String -Path $h -Pattern 'lerobot' | Select-Object -Last 25 | ForEach-Object { W $_.Line } } else { W "no history file" }
} catch { W "ERROR: $_" }

W "`n== done"
