New-Variable -Name "PROJECT_UNDERSCORE" -Value "epictl"
New-Variable -Name "PROJECT_SLUG" -Value "epictl"
Write-Output "Cleaning up build directories"
if (Test-Path .\build) { Remove-Item .\build\* -Recurse -Force -Confirm:$false }
if (Test-Path .\dist) { Remove-Item .\dist\* -Recurse -Force -Confirm:$false }
Write-Output "Building executables"
poetry run pyinstaller run_epictl.py --name $PROJECT_SLUG --noconfirm --paths=.\src\
Write-Output "Build complete!"
