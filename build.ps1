param([string]$BlenderPath = '', [ValidateSet('G0')][string]$Stage = 'G0')
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
if (-not $BlenderPath) { $BlenderPath = $env:BLENDER_EXE }
if (-not $BlenderPath) {
    $cmd = Get-Command blender.exe -ErrorAction SilentlyContinue
    if ($cmd) { $BlenderPath = $cmd.Source }
}
if (-not $BlenderPath) {
    $base = Join-Path $env:ProgramFiles 'Blender Foundation'
    if (Test-Path -LiteralPath $base) {
        $candidates = @(Get-ChildItem -LiteralPath $base -Directory | ForEach-Object {
            $candidate = Join-Path $_.FullName 'blender.exe'
            if (Test-Path -LiteralPath $candidate -PathType Leaf) { $candidate }
        })
        $preferred = @($candidates | Where-Object { $_ -match 'Blender 4\.5' })
        if ($preferred.Count -eq 1) { $BlenderPath = $preferred[0] }
        elseif ($candidates.Count -eq 1) { $BlenderPath = $candidates[0] }
        elseif ($candidates.Count -gt 1) { throw 'Multiple Blender installations found. Pass -BlenderPath explicitly.' }
    }
}
if (-not $BlenderPath -or -not (Test-Path -LiteralPath $BlenderPath -PathType Leaf)) { throw 'Blender not found. Install/locate Blender manually with owner approval, or pass -BlenderPath.' }
$BlenderPath = (Resolve-Path -LiteralPath $BlenderPath).Path
$run = Join-Path $root ('output/G0/' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $run -Force | Out-Null
$script = Join-Path $root 'scripts/preflight.py'
$log = Join-Path $run 'blender.log'
& $BlenderPath --background --factory-startup --disable-autoexec --python-exit-code 1 --python $script -- $run 2>&1 | Tee-Object -FilePath $log
$code = $LASTEXITCODE
if ($code -ne 0) { throw "Blender exited with code $code. See $log" }
foreach ($file in @('smoke.blend','smoke.png','report.json')) {
    $p = Join-Path $run $file
    if (-not (Test-Path -LiteralPath $p -PathType Leaf) -or (Get-Item -LiteralPath $p).Length -eq 0) { throw "Missing output: $p" }
}
$report = Get-Content -LiteralPath (Join-Path $run 'report.json') -Raw | ConvertFrom-Json
if ($report.status -ne 'PASS') { throw 'G0 smoke test did not report PASS.' }
Write-Host "G0 automated smoke test PASS. Visual review and owner approval pending. Outputs: $run"
