param([Parameter(Mandatory)][string]$Game)
$Game=(Resolve-Path -LiteralPath $Game).Path
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
$m="$Game\NuclearOption_Data\Managed"
$core="$Game\BepInEx\core"
$csc=Get-ChildItem "$env:ProgramFiles\dotnet\sdk\*\Roslyn\bincore\csc.dll" |Sort-Object FullName -Descending|Select-Object -First 1
$refs=Get-ChildItem "$m\*.dll" |Where-Object Name -Match '^(mscorlib|netstandard|System|System.Core|Assembly-CSharp|UnityEngine(\..*)?|Unity.Addressables|Unity.ResourceManager|Unity.InputSystem|Unity.TextMeshPro|Rewired_Core|Mirage|UniTask|Unity.Collections|Unity.Mathematics)\.dll$' |ForEach-Object {"/r:$($_.FullName)"}
$buildArgs=@('/nologo','/nostdlib','/target:library','/optimize+',"/r:$core\BepInEx.dll","/r:$core\0Harmony.dll")+$refs
dotnet $csc.FullName @buildArgs /out:Nautilus.dll Runtime.cs Tern.cs TernAudio.cs TernIdentity.cs TernTransit.cs TernModel.cs TernFit.cs /resource:Tern.bin,V19.Tern Cabin.cs SeatedPilot.cs /resource:Cabin.bin,V19.Cabin Damage.cs /resource:Hulls.bin,V19.Hulls Ship.cs Airframe.cs Instruments.cs /resource:Elevation.png,V19.Elevation DeckFinish.cs /resource:Enamel.png,V19.Enamel /resource:Peen.png,V19.Peen Finish.cs /resource:GreyCoat.png,V19.BDF /resource:BlueCoat.png,V19.Coat /resource:Micro.png,V19.Micro /resource:Mask.png,V19.Mask HullSupport.cs Zones.cs /resource:Zones.png,Nautilus.Zones /resource:Zones.txt,Nautilus.Names
if($LASTEXITCODE){throw 'Compile failed'}
} finally {Pop-Location}
