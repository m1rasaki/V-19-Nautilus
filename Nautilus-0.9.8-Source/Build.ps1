# Compile only the public runtime. Never writes to the supplied game directory.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Game)
$ErrorActionPreference = 'Stop'
$Game = (Resolve-Path -LiteralPath $Game).Path
$m = Join-Path $Game 'NuclearOption_Data/Managed'
$core = Join-Path $Game 'BepInEx/core'
foreach ($path in "$m/Assembly-CSharp.dll","$core/BepInEx.dll","$core/0Harmony.dll") {
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing build reference $path" }
}
$sdk = (dotnet --version)
if ($LASTEXITCODE) { throw 'Install the .NET SDK.' }
$csc = Get-ChildItem "$env:ProgramFiles/dotnet/sdk/$sdk/Roslyn/bincore/csc.dll" -ErrorAction Stop
$dest = Join-Path $PSScriptRoot 'build'
New-Item -ItemType Directory -Path $dest -Force | Out-Null
Push-Location (Join-Path $PSScriptRoot 'runtime')
try {
    $refs=Get-ChildItem "$m\*.dll" |Where-Object Name -Match '^(mscorlib|netstandard|System|System.Core|Assembly-CSharp|UnityEngine(\..*)?|Unity.Addressables|Unity.ResourceManager|Unity.InputSystem|Unity.TextMeshPro|Rewired_Core|Mirage|UniTask|Unity.Collections|Unity.Mathematics)\.dll$' |ForEach-Object {"/r:$($_.FullName)"}
    $buildArgs=@('/nologo','/nostdlib','/target:library','/optimize+',"/r:$core\BepInEx.dll","/r:$core\0Harmony.dll")+$refs
    dotnet $csc.FullName @buildArgs "/out:$dest/Nautilus.dll" Runtime.cs Cabin.cs SeatedPilot.cs /resource:Cabin.bin,V19.Cabin Damage.cs /resource:Hulls.bin,V19.Hulls Ship.cs Airframe.cs Instruments.cs /resource:Elevation.png,V19.Elevation DeckFinish.cs /resource:Enamel.png,V19.Enamel /resource:Peen.png,V19.Peen Finish.cs /resource:GreyCoat.png,V19.BDF /resource:BlueCoat.png,V19.Coat /resource:Micro.png,V19.Micro /resource:Mask.png,V19.Mask HullSupport.cs Zones.cs /resource:Zones.png,Nautilus.Zones /resource:Zones.txt,Nautilus.Names
    if($LASTEXITCODE){throw "Runtime compile failed"}
    Get-Item -LiteralPath "$dest/Nautilus.dll"
} finally { Pop-Location }
