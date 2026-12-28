# Run from the existing MCLOS build workstation.
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $compiler = Join-Path $env:ProgramFiles 'Java\jdk-21\bin\javac.exe'
    & $compiler --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED -d classes Panel.java
    if ($LASTEXITCODE -ne 0) { throw 'Panel.java compilation failed' }
    & wsl.exe -d opibuild -u root -- bash -lc 'set -e; bash image.sh export; python3 verify.py'
    if ($LASTEXITCODE -ne 0) { throw 'MCLOS build or verification failed' }
    $digest = (Get-FileHash -LiteralPath .\MCLOS-H5-Atom.img -Algorithm SHA256).Hash
    if ($digest -ne (Get-Content -LiteralPath .\MCLOS-H5-Atom.img.sha256).Split(' ')[0]) { throw 'SHA-256 mismatch' }
    Write-Output "MCLOS-H5-Atom.img SHA256 $digest"
} finally {
    Pop-Location
}
