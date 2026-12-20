# V-19 Nautilus 0.9.8

Nautilus is an amphibious VTOL radar picket for Nuclear Option. This release combines the flight, damage, cockpit and canopy updates in a single mod.

**Players** should download `Nautilus-0.9.8-Cockpit.zip` and follow [INSTALL.txt](INSTALL.txt). This source tree is for developers. The 0.9.8 runtime uses the existing 0.9.3 aircraft bundle.

## Build the runtime on Windows

Use a local copy of Nuclear Option 0.35 (Windows Mono build `4ef2cea3b2d3`) with BepInEx 5.4.23.4 and Blueprinter 2.2.0. The compiler reads the game's managed assemblies and the BepInEx core assemblies from this folder. They are not included. Use PowerShell 7 and the .NET SDK in its default Windows location. The verified SDK was 10.0.203.

From the extracted source root, substitute the path to your game folder.

```powershell
./Build.ps1 -Game "D:\Games\Nuclear Option"
```

The script writes `build/Nautilus.dll` and leaves the game directory unchanged. For a runtime-only change, use that DLL with the release's `Nautilus_0.9.3.nobp` in a separate test installation. Do not load multiple copies of the mod. The compiled DLL's timestamp and module ID change with each build.

## Source map

- `runtime/` contains the shipping C# sources, generator scripts and embedded resources. Runtime.cs binds the aircraft. Cabin.cs and SeatedPilot.cs handle animation. Instruments.cs uses the game's own VTOL display and ammunition indicators. Damage.cs and HullSupport.cs handle damage and flotation.
- `components/` generates the component assembly against the original reference hull. Its cockpit geometry is the base for the later refit.
- `airframe/` replaces the reference shell, aligns the panel edges and generates the mesh and livery maps. NautilusBuild.cs is the Unity editor entry point. The supplied panel PNGs and the runtime damage atlas are source inputs.

## Regenerate geometry and resources

Skip this section for C# changes. For art changes, work in a scratch copy. Regeneration overwrites generated meshes and maps, including the embedded resources. The tested environment used Python 3.14.4, NumPy 2.5.4, Pillow 13.0.0 and the Windows Arial Bold font. Install the packages in a Python environment of your choice.

```powershell
python -m pip install -r requirements.txt
python -X utf8 Regenerate.py
./Build.ps1 -Game "D:\Games\Nuclear Option"
```

Regenerate.py builds both shells at 0.031 m resolution, combines the parts, runs the geometry audit and rebuilds the runtime resources. Use the generated Assembly.dat intermediates only from your own run. They use Python pickle. Run the full sequence when rebuilding because Export.py alters the input shell. Review the component indices in runtime/Cabin.py if you change part ordering.

## Export a changed Unity bundle

Use a clean, separate Blueprinter Editor project prepared for the matching game version, including its local placeholder assets and cache. The release used Unity 2022.3.62f2. The editor project, game assets, third-party dependencies and private test harness are excluded from this archive.

After regeneration, close Unity and run the following command with your own path.

```powershell
./Export-Unity.ps1 -Project "D:\Modding\Blueprinter-Editor"
```

The helper stages the generated inputs in that editor project and invokes NautilusBuild.Run. Look for `NAUTILUS BUILT 1` in NautilusBuild.Run.log and the bundle under NautilusExport. Pair a changed bundle with the DLL generated from the same geometry.

## Verification

A clean source rebuild reproduced the release mesh data, plan and runtime resources. The runtime compiled against the matching local references. The new export helper was syntax-checked only. The install archive contains the tested Unity bundle. The source package contains no compiled DLL, game installation, decompiled game code or private lab files.
