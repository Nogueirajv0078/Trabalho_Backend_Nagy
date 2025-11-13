# start-all.ps1
$base = "C:\Users\joaov\Downloads\Nagy\Nagy\expense-control"

Write-Host "INICIANDO TODOS OS SERVIÇOS..." -ForegroundColor Green

# Terminal 1: transactions_service (5002)
Start-Process powershell -ArgumentList "-NoExit -Command cd '$base\transactions_service'; .\.venv\Scripts\Activate.ps1; python app.py" -WindowStyle Normal

# Aguarda 2 segundos
Start-Sleep -Seconds 2

# Terminal 2: auth_service (5001)
Start-Process powershell -ArgumentList "-NoExit -Command cd '$base\auth_service'; .\.venv\Scripts\Activate.ps1; python app.py" -WindowStyle Normal

# Aguarda 2 segundos
Start-Sleep -Seconds 2

# Terminal 3: reports_service (5003)
Start-Process powershell -ArgumentList "-NoExit -Command cd '$base\reports_service'; .\.venv\Scripts\Activate.ps1; python app.py" -WindowStyle Normal

# Aguarda 2 segundos
Start-Sleep -Seconds 2

# Terminal 4: frontend (5000)
Start-Process powershell -ArgumentList "-NoExit -Command cd '$base\frontend'; .\.venv\Scripts\Activate.ps1; python app.py" -WindowStyle Normal

Write-Host "`nTODOS OS 4 SERVIÇOS INICIADOS!" -ForegroundColor Cyan
Write-Host "Acesse: http://localhost:5000" -ForegroundColor Yellow