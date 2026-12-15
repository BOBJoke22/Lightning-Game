Stop-Process -Name python, pythonw -Force -ErrorAction SilentlyContinue
$py = "C:\Users\amira\AppData\Local\Programs\Python\Python312\python.exe"
$pyw = "C:\Users\amira\AppData\Local\Programs\Python\Python312\pythonw.exe"
Get-ChildItem "C:\FrameRate-Foundry\gameboost\*.py" | ForEach-Object { & $py -m py_compile $_.FullName }
if ($LASTEXITCODE -ne 0) {
    Write-Host "Syntax error detected above! Fix before launching." -ForegroundColor Red
    exit 1
}
Remove-Item "$env:LOCALAPPDATA\FrameRateFoundry\runtime.log" -ErrorAction SilentlyContinue
Start-Process $pyw -ArgumentList "C:\FrameRate-Foundry\main.py" -WorkingDirectory "C:\FrameRate-Foundry"
Start-Sleep -Milliseconds 900
if (Test-Path "$env:LOCALAPPDATA\FrameRateFoundry\runtime.log") {
    Write-Host "RUNTIME ERROR:" -ForegroundColor Red
    Get-Content "$env:LOCALAPPDATA\FrameRateFoundry\runtime.log"
} else {
    Write-Host "Lightning Game launched cleanly!" -ForegroundColor Green
}
