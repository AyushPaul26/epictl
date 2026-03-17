New-Variable -Name "PROJECT_UNDERSCORE" -Value "epictl"
New-Variable -Name "PROJECT_SLUG" -Value "epictl"
Write-Output "Cleaing up build directories"
Remove-Item .\build\* -Recurse -Force -Confirm:$false
Remove-Item .\dist\* -Recurse -Force -Confirm:$false
Write-Output "Building executables"
poetry run pyinstaller src/cli.py --name $PROJECT_SLUG --noconfirm --hidden-import pymssql --paths=.\src\
Write-Output "Build complete!"
