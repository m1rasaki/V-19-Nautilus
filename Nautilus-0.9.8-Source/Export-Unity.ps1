# Optional. Supply a separate, prepared Blueprinter Editor project.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Project,
    [string]$Unity='C:/Program Files/Unity/Hub/Editor/2022.3.62f2/Editor/Unity.exe'
)
$ErrorActionPreference='Stop'
$Project=(Resolve-Path -LiteralPath $Project).Path
$art=Join-Path $PSScriptRoot 'airframe'
$inputs=@('Nautilus.meshdata','Plan.png','Factory.png','Display.png','Standby.png','Readout.png','Status.png','DeckL.png','DeckR.png','ConsoleL.png','ConsoleR.png','Keys0.png','Keys1.png','Keys2.png','Keys3.png')
$assets=Join-Path $Project 'Assets'
if (!(Test-Path -LiteralPath $Unity -PathType Leaf)) { throw 'Supply the Unity Editor executable with -Unity.' }
if (!(Test-Path -LiteralPath "$assets/Blueprinter/_donotship/MonoBehaviour/VTOLTrainer1_PLACEHOLDER.asset")) { throw 'Prepare matching local Blueprinter placeholders first.' }
foreach ($name in $inputs) {
    if (!(Test-Path -LiteralPath "$art/$name" -PathType Leaf)) { throw "Missing $name. Run Regenerate.py first." }
}
foreach ($name in ($inputs + @('Assets/Editor/NautilusBuild.cs','Assets/Blueprinter/Mods/Nautilus','NautilusExport','NautilusBuild.Run.log'))) {
    if (Test-Path -LiteralPath "$Project/$name") { throw "Existing $name. Use a clean copy of the prepared editor project." }
}
New-Item -ItemType Directory -Path "$assets/Editor" -Force | Out-Null
foreach ($name in $inputs) { Copy-Item -LiteralPath "$art/$name" -Destination $Project }
Copy-Item -LiteralPath "$art/NautilusBuild.cs" -Destination "$assets/Editor"
$log=Join-Path $Project 'NautilusBuild.Run.log'
& $Unity -batchmode -quit -projectPath $Project -executeMethod NautilusBuild.Run -logFile $log | Out-Null
if ($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -Pattern 'NAUTILUS BUILT 1' -Quiet)) { throw "Check $log" }
Get-Item -LiteralPath "$Project/NautilusExport/Nautilus_0.9.3.nobp"
