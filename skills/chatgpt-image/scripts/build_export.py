"""Build the export package of the skill this script lives in (generic: copy it into any skill's scripts/).

Writes into <out_dir> (default: ~/Downloads/<Name>_Export):
  <Name>.zip                   the skill folder zipped (<Name>/SKILL.md at the top) - copy into
                               .claude/skills by hand or upload where a skill zip is accepted
  Install-<Name>.cmd           ONE self-contained file: the same zip embedded as base64 plus the installer.
                               Double-click it (or run it with /quiet) to install the skill.

usage:  python build_export.py [out_dir]
"""
import base64
import io
import pathlib
import sys
import zipfile

SKILL = pathlib.Path(__file__).resolve().parents[1]
NAME = SKILL.name
VERSION = (SKILL / "version.txt").read_text(encoding="utf-8").strip()
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_EXT = {".pyc"}

# Batch part runs first, hands the PowerShell block below to powershell.exe and exits before the
# PowerShell block and the payload, so cmd never parses them. The markers are built by concatenation
# so the command line does not match itself.
CMD_HEAD = r"""@echo off
setlocal
title __NAME__ skill - installer
rem One-file installer for the __NAME__ Claude Code skill (version __VERSION__).
rem   Install-__NAME__.cmd          install (double-click)
rem   Install-__NAME__.cmd /quiet   install without the final pause
rem Target: %CLAUDE_CONFIG_DIR%\skills\__NAME__ when that variable is set,
rem         otherwise %USERPROFILE%\.claude\skills\__NAME__.
rem An existing copy is moved to ...\.claude\skill-backups\__NAME___<date> first.
set "MUI_SELF=%~f0"
set "MUI_QUIET="
if /i "%~1"=="/quiet" set "MUI_QUIET=1"
echo.
echo  __NAME__ skill __VERSION__ - installer
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=[IO.File]::ReadAllText($env:MUI_SELF); $b='<#MUI'+'_PS'; $e='MUI'+'_PS#>'; $i=$s.IndexOf($b); $j=$s.IndexOf($e); iex $s.Substring($i+$b.Length, $j-$i-$b.Length)"
set "MUI_RC=%ERRORLEVEL%"
echo.
if not defined MUI_QUIET pause
exit /b %MUI_RC%
"""

PS_BLOCK = r"""<#MUI_PS
$ErrorActionPreference = 'Stop'
$name = '__NAME__'
$version = '__VERSION__'
try {
  $text = [IO.File]::ReadAllText($env:MUI_SELF)
  $mark = '::PAY' + 'LOAD::'
  $at = $text.LastIndexOf($mark)
  if ($at -lt 0) { throw 'payload not found - this installer file is damaged, download it again' }
  $bytes = [Convert]::FromBase64String(($text.Substring($at + $mark.Length) -replace '[^A-Za-z0-9+/=]', ''))

  $root = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE '.claude' }
  $skills = Join-Path $root 'skills'
  $dst = Join-Path $skills $name
  $tmp = Join-Path ([IO.Path]::GetTempPath()) ('mui_' + [guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Force -Path $tmp | Out-Null
  $zip = Join-Path $tmp 'payload.zip'
  [IO.File]::WriteAllBytes($zip, $bytes)
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  [IO.Compression.ZipFile]::ExtractToDirectory($zip, (Join-Path $tmp 'x'))
  $src = Join-Path (Join-Path $tmp 'x') $name
  if (-not (Test-Path -LiteralPath (Join-Path $src 'SKILL.md'))) { throw 'payload has no SKILL.md' }

  New-Item -ItemType Directory -Force -Path $skills | Out-Null
  if (Test-Path -LiteralPath $dst) {
    $bk = Join-Path (Join-Path $root 'skill-backups') ($name + '_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
    New-Item -ItemType Directory -Force -Path (Split-Path $bk) | Out-Null
    Move-Item -LiteralPath $dst -Destination $bk
    Write-Host " [..] Old copy moved to $bk"
  }
  Copy-Item -LiteralPath $src -Destination $dst -Recurse
  Remove-Item -LiteralPath $tmp -Recurse -Force

  $n = (Get-ChildItem -LiteralPath $dst -Recurse -File).Count
  Write-Host " [OK] $name $version installed ($n files)"
  Write-Host "      $dst"
  Write-Host '      Open a new Claude Code session: the skill shows up as /__NAME__.'
  exit 0
} catch {
  Write-Host (' [X] ' + $_.Exception.Message) -ForegroundColor Red
  exit 1
}
MUI_PS#>
"""


def build_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(SKILL.rglob("*")):
            rel = p.relative_to(SKILL)
            if p.is_dir() or SKIP_DIRS & set(rel.parts) or p.suffix in SKIP_EXT:
                continue
            z.write(p, f"{NAME}/{rel.as_posix()}")
    return buf.getvalue()


def size(n: int) -> str:
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} KB"


def main() -> None:
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home() / "Downloads" / f"{NAME}_Export"
    out.mkdir(parents=True, exist_ok=True)
    data = build_zip()
    (out / f"{NAME}.zip").write_bytes(data)

    b64 = base64.b64encode(data).decode("ascii")
    lines = [b64[i:i + 76] for i in range(0, len(b64), 76)]
    text = (CMD_HEAD + PS_BLOCK).replace("__NAME__", NAME).replace("__VERSION__", VERSION)
    text += "::PAYLOAD::\n" + "\n".join(lines) + "\n"
    # cmd.exe wants CRLF line endings
    (out / f"Install-{NAME}.cmd").write_bytes(text.replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii"))

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        count = len(z.namelist())
    print(f"{NAME} {VERSION}: {count} files")
    print(f"  {out / (NAME + '.zip')}  ({size(len(data))})")
    print(f"  {out / ('Install-' + NAME + '.cmd')}  ({size((out / ('Install-' + NAME + '.cmd')).stat().st_size)})")


if __name__ == "__main__":
    main()
