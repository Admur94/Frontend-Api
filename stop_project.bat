@echo off
title CineWave - Zatrzymywanie serwerow
echo Zatrzymywanie serwerow CineWave na portach 8000 oraz 5500...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$conns = Get-NetTCPConnection -LocalPort 8000,5500 -State Listen -ErrorAction SilentlyContinue; if ($conns) { $pids = $conns | Select-Object -ExpandProperty OwningProcess -Unique; foreach ($p in $pids) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue; Write-Host ('Zatrzymano proces PID: ' + $p) } } else { Write-Host 'Brak aktywnych serwerow na portach 8000 i 5500.' }; Start-Sleep -Seconds 2"
