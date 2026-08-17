$ErrorActionPreference = 'Stop'

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host 'No se encontró Node.js. Instálalo desde https://nodejs.org y vuelve a intentarlo.' -ForegroundColor Red
  Read-Host 'Presiona Enter para cerrar'
  exit 1
}

$secureKey = Read-Host 'Pega tu nueva clave de OpenAI (no se mostrará ni se guardará)' -AsSecureString
if ($secureKey.Length -eq 0) {
  Write-Host 'No se ingresó ninguna clave.' -ForegroundColor Yellow
  exit 1
}

$keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
$serverProcess = $null
try {
  $env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)
  $nodePath = (Get-Command node).Source
  $serverFile = Join-Path $PSScriptRoot 'server.mjs'

  $previousServer = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($null -ne $previousServer) {
    $previousProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($previousServer.OwningProcess)"
    if ($null -ne $previousProcess -and $previousProcess.CommandLine -like "*$serverFile*") {
      Write-Host 'Cerrando la versión anterior de Lumen...' -ForegroundColor Yellow
      Stop-Process -Id $previousServer.OwningProcess -Force
      Start-Sleep -Milliseconds 300
    }
    else {
      throw 'El puerto 3000 está ocupado por otro programa. Ciérralo antes de iniciar Lumen.'
    }
  }

  Write-Host 'Iniciando Lumen...' -ForegroundColor Cyan
  $serverProcess = Start-Process -FilePath $nodePath -ArgumentList ('"{0}"' -f $serverFile) -NoNewWindow -PassThru

  $ready = $false
  for ($attempt = 0; $attempt -lt 15; $attempt++) {
    if ($serverProcess.HasExited) {
      throw 'El servidor se cerró antes de poder iniciarse.'
    }
    if (Test-NetConnection -ComputerName '127.0.0.1' -Port 3000 -InformationLevel Quiet -WarningAction SilentlyContinue) {
      $ready = $true
      break
    }
    Start-Sleep -Milliseconds 200
  }

  if (-not $ready) {
    throw 'Lumen no pudo abrir el puerto local 3000.'
  }

  Write-Host 'Lumen está listo en http://localhost:3000' -ForegroundColor Green
  Start-Process 'http://localhost:3000'
  Wait-Process -Id $serverProcess.Id
}
finally {
  if ($null -ne $serverProcess -and -not $serverProcess.HasExited) {
    Stop-Process -Id $serverProcess.Id -ErrorAction SilentlyContinue
  }
  $env:OPENAI_API_KEY = $null
  if ($keyPointer -ne [IntPtr]::Zero) {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)
  }
}
