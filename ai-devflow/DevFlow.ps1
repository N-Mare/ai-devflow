# AI DevFlow CLI · PowerShell 7
$python = Get-Command -Name python -CommandType Application -ErrorAction Stop | Select-Object -First 1
$entry = Join-Path -Path $PSScriptRoot -ChildPath 'devflow.py'
& $python.Source -X utf8 -B $entry @args
exit $LASTEXITCODE
