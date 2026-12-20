"""Rebuild the procedural geometry and embedded resources on Windows."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent

def run(folder, script, *args):
    print(f"Building {folder}/{script}", flush=True)
    subprocess.run([sys.executable, "-X", "utf8", script, *args],
                   cwd=root / folder, check=True)

if __name__ == "__main__":
    # The component layout uses its original shell as a reference surface.
    run("components", "Form.py", ".031")
    run("components", "Parts.py")
    run("airframe", "Form.py", ".031")
    # Restore a fresh shell before Export.py straightens its cut edges.
    for script in ["prep.py", "Inlay.py", "Export.py", "Verify.py", "finish.py"]:
        run("airframe", script)
    for name in ["GreyCoat.png", "BlueCoat.png", "Micro.png", "Mask.png"]:
        (root / "runtime" / name).write_bytes((root / "airframe" / name).read_bytes())
    for script in ["Fit.py", "Cabin.py", "Enamel.py", "Profile.py"]:
        run("runtime", script)

