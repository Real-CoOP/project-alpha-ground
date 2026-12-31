# Project Alpha - one-time installer for a new PC.
# Adds the marketplace, installs the plugin, and sets up a SessionStart hook that keeps it updated from GitHub every
# session (the desktop app sets DISABLE_AUTOUPDATER=1, so the app's own auto-updater is off; the hook runs the explicit
# `claude plugin update`, which pulls from GitHub - no file is ever copied by hand).
#
#   powershell -ExecutionPolicy Bypass -File install.ps1
#
$ErrorActionPreference = 'Stop'
$Repo    = 'Real-CoOP/project-alpha-ground'
$Market  = 'project-alpha'
$Plugin  = 'project-alpha@project-alpha'
$Claude  = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE '.claude' }
$Utf8    = New-Object System.Text.UTF8Encoding $false   # no BOM: Claude Code refuses a settings.json that starts with one

function Find-ClaudeExe {
    $cmd = Get-Command claude -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    $exe = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA 'Claude-Data\claude_*\claude-code\*\*\claude.exe') -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($exe) { return $exe.FullName }
    throw "The 'claude' command was not found. Install Claude Code first."
}

$exe = Find-ClaudeExe
Write-Host "Using claude: $exe"

# Adding a GitHub marketplace makes Claude Code clone it, which needs system `git`. If git is missing but this script
# sits inside the downloaded repo folder, install from that local folder instead (no git, but no GitHub auto-update).
$hasGit = [bool](Get-Command git -CommandType Application -ErrorAction SilentlyContinue)
$localManifest = if ($PSScriptRoot) { Join-Path $PSScriptRoot '.claude-plugin\marketplace.json' } else { $null }
if ($hasGit) {
    Write-Host "Adding marketplace from GitHub ..."
    $null | & $exe plugin marketplace add $Repo 2>&1 | Out-Host
} elseif ($localManifest -and (Test-Path $localManifest)) {
    Write-Host "git not found - adding marketplace from this local folder (updates will be manual) ..."
    $null | & $exe plugin marketplace add $PSScriptRoot 2>&1 | Out-Host
} else {
    throw "git is not installed and no local plugin folder was found. Install git (winget install --id Git.Git -e) and re-run, or download this repo's ZIP and run install.cmd from inside the extracted folder."
}
Write-Host "Installing / updating $Plugin ..."
$null | & $exe plugin install $Plugin 2>&1 | Out-Host
$null | & $exe plugin marketplace update $Market 2>&1 | Out-Host
$null | & $exe plugin update $Plugin 2>&1 | Out-Host

# 1) the update script, in a stable location (the plugin's own cache path changes with every version)
$updater = Join-Path $Claude 'project-alpha-update.ps1'
@'
# Keeps project-alpha@project-alpha updated from GitHub on every Claude session start.
$ErrorActionPreference = 'SilentlyContinue'
$env:DISABLE_AUTOUPDATER = '0'
$env:FORCE_AUTOUPDATE_PLUGINS = '1'
$exe = (Get-Command claude -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $exe) {
    $exe = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA 'Claude-Data\claude_*\claude-code\*\*\claude.exe') -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1 | ForEach-Object FullName
}
if (-not $exe) { exit 0 }
$null | & $exe plugin marketplace update project-alpha 2>&1 | Out-Null
$null | & $exe plugin update project-alpha@project-alpha 2>&1 | Out-Null
exit 0
'@ | Set-Content -Path $updater -Encoding utf8
Write-Host "Wrote updater: $updater"

# 2) the SessionStart hook in settings.json (append, no duplicate, no BOM)
$settings = Join-Path $Claude 'settings.json'
if (Test-Path $settings) {
    $json = [IO.File]::ReadAllText($settings) | ConvertFrom-Json
} else {
    New-Item -ItemType Directory -Force -Path $Claude | Out-Null
    $json = [pscustomobject]@{}
}
if (-not $json.hooks) { $json | Add-Member hooks ([pscustomobject]@{}) -Force }
$start = @($json.hooks.SessionStart) | Where-Object { $_ }
if (-not ($start | Where-Object { ($_ | ConvertTo-Json -Depth 20) -match 'project-alpha-update\.ps1' })) {
    $entry = [pscustomobject]@{ hooks = @([pscustomobject]@{
        type = 'command'; command = 'powershell.exe'
        args = @('-NoProfile','-ExecutionPolicy','Bypass','-WindowStyle','Hidden','-File', $updater)
        timeout = 120 }) }
    $json.hooks | Add-Member SessionStart (@($start) + $entry) -Force
    [IO.File]::WriteAllText($settings, ($json | ConvertTo-Json -Depth 50), $Utf8)
    Write-Host "Added SessionStart update hook to $settings"
} else {
    Write-Host "Update hook already present."
}

Write-Host ""
Write-Host "Done. Restart Claude."
