# Installs LeRobot (Feetech extra) + ABBRobotEGM + pynput into a NEW Python 3.12 environment.
# Environment: %USERPROFILE%\lerobot_env   (outside the git repo). Nothing else is changed.
# Log: setup_lerobot_log.txt next to this file. Takes several minutes (PyTorch is large).
$log = Join-Path $PSScriptRoot "setup_lerobot_log.txt"
"" | Out-File -FilePath $log -Encoding utf8
function W($t) { Write-Host $t; $t | Out-File -FilePath $log -Append -Encoding utf8 }
$envDir = Join-Path $env:USERPROFILE "lerobot_env"
$py = Join-Path $envDir "Scripts\python.exe"

W "== $(Get-Date)  start"
W "-- 1. uv (fast installer that can also fetch Python 3.12)"
(& py -m pip install --user --upgrade uv 2>&1) | Out-String | ForEach-Object { W $_ }

W "-- 2. create Python 3.12 environment at $envDir"
if (-not (Test-Path $py)) { (& py -m uv venv --python 3.12 $envDir 2>&1) | Out-String | ForEach-Object { W $_ } } else { W "already exists, reusing" }

W "-- 3. install packages (long step)"
(& py -m uv pip install --python $py "lerobot[feetech]" ABBRobotEGM pynput numpy 2>&1) | Out-String | ForEach-Object { W $_ }

W "-- 4. checks"
$code = @"
import sys, importlib.util as u, dataclasses
print('python', sys.version.split()[0])
import lerobot
print('lerobot', getattr(lerobot, '__version__', '?'))
print('ABBRobotEGM', bool(u.find_spec('ABBRobotEGM')), 'pynput', bool(u.find_spec('pynput')))
for mod in ('lerobot.teleoperators.so101_leader', 'lerobot.teleoperators.so_leader'):
    try:
        m = __import__(mod, fromlist=['x'])
        print('IMPORT OK:', mod, [n for n in dir(m) if 'SO101' in n])
        C = getattr(m, 'SO101LeaderConfig', None)
        if C: print('SO101LeaderConfig fields:', [f.name for f in dataclasses.fields(C)])
    except Exception as e:
        print('import failed:', mod, type(e).__name__, e)
"@
(& $py -c $code 2>&1) | Out-String | ForEach-Object { W $_ }
W "== $(Get-Date)  done"
