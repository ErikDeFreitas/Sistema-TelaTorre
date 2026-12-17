# Gera dist\TelaTorre.exe (arquivo único, com Python e bibliotecas dentro).
# Uso, na pasta do projeto:  powershell -ExecutionPolicy Bypass -File scripts\gerar_exe.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

.venv\Scripts\python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Testes falharam; exe não gerado." }

.venv\Scripts\pyinstaller --noconfirm --clean --onefile --windowed `
  --name TelaTorre `
  --paths . `
  --collect-submodules telatorre `
  --collect-data tcm_ui `
  --icon telatorre\recursos\telatorre.ico `
  --add-data "telatorre\recursos\telatorre.ico;telatorre\recursos" `
  --exclude-module PySide6.QtWebEngineCore `
  --exclude-module PySide6.QtWebEngineWidgets `
  --exclude-module PySide6.QtQml `
  --exclude-module PySide6.QtQuick `
  --exclude-module PySide6.QtPdf `
  --exclude-module PySide6.QtMultimedia `
  --exclude-module PySide6.Qt3DCore `
  --exclude-module tkinter `
  telatorre\executavel.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falhou." }

$hash = (Get-FileHash dist\TelaTorre.exe -Algorithm SHA256).Hash.ToLower()
[System.IO.File]::WriteAllText("$PWD\dist\TelaTorre.exe.sha256", "$hash  TelaTorre.exe`n")

$versao = (Select-String -Path telatorre\__init__.py -Pattern 'VERSAO = "(.+)"').Matches[0].Groups[1].Value
Write-Host "Pronto: dist\TelaTorre.exe e dist\TelaTorre.exe.sha256 (versao $versao)"
