"""Write the laptop's render queue for the clips that follow the VO (light, camera and movement, basic and directed).

  python build/vo30_queue.py STUDIO_DIR      -> STUDIO_DIR/render_vo30.ps1 (launch it detached)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from beats30 import REAL_VO, render_jobs  # noqa: E402

BLENDER = r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"


def main():
    studio = Path(sys.argv[1]).resolve()
    if not REAL_VO:
        sys.exit("plan/vo30_words.json is missing: these renders must follow the real VO")
    out = studio / "c30v"
    lines = ['$ErrorActionPreference = "Continue"', f'$B = "{BLENDER}"', f'$O = "{out}"',
             'New-Item -ItemType Directory -Force $O | Out-Null', '$log = Join-Path $O "queue.log"',
             'function Write-Step($m) { Add-Content -Path $log -Value ("{0}  {1}" -f (Get-Date -Format "HH:mm:ss"), $m) }',
             f'Set-Location "{ROOT / "blender"}"',
             'Get-ChildItem -Path $O -Recurse -Filter "*.png" | Where-Object { $_.Length -eq 0 } | Remove-Item -Force',
             'Write-Step "start"']
    for name, script, args in render_jobs(out=str(out).replace("\\", "/")):
        quoted = ",".join(f'"{a}"' for a in ["-b", "--factory-startup", "-P", script, "--", *args])
        lines += [f'Write-Step "begin {name}"', f'& $B @({quoted}) *> (Join-Path $O "{name}.log")',
                  f'Write-Step ("end {name} exit " + $LASTEXITCODE)']
    lines.append('Write-Step "done"')
    (studio / "render_vo30.ps1").write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    print("wrote", studio / "render_vo30.ps1")


if __name__ == "__main__":
    main()
