<#
.SYNOPSIS
    Build the BPI Windows desktop release (portable folder + installer + ZIP).

.DESCRIPTION
    Produces:
      release\BPI-Portable-1.0.0\       self-contained portable app
      release\BPI-Setup-1.0.0.exe       per-user Inno Setup installer
      release\BPI-1.0.0-Windows.zip     final submission archive

    Prerequisites:
      - Python 3.12 build virtual environment at .buildvenv
      - Node.js + npm
      - Inno Setup 6

.PARAMETER SkipFrontend
    Reuse the existing frontend\dist build.

.PARAMETER SkipInstaller
    Build the portable app and ZIP but not the installer.

.PARAMETER Version
    Product version, default 1.0.0.
#>
param(
    [switch]$SkipFrontend,
    [switch]$SkipInstaller,
    [string]$Version = "1.0.0"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Python = Join-Path $Root ".buildvenv\Scripts\python.exe"
$Build = Join-Path $Root "build"
$Dist = Join-Path $Build "dist"
$Payload = Join-Path $Build "tesseract"
$Release = Join-Path $Root "release"
$Portable = Join-Path $Release "BPI-Portable-$Version"
$Package = Join-Path $Release "BPI-$Version-Windows"
$ZipPath = Join-Path $Release "BPI-$Version-Windows.zip"

function Write-Step([string]$Text) {
    Write-Host ""
    Write-Host "==> $Text" -ForegroundColor Cyan
}

function Assert-Path([string]$Path, [string]$Label) {
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "$Label was not found: $Path"
    }
}

Assert-Path $Python "Python build environment"
Assert-Path (Join-Path $Root "frontend") "Frontend folder"
Assert-Path (Join-Path $Root "tools\tesseract\tesseract.exe") "Tesseract"
New-Item -ItemType Directory -Force -Path $Build, $Release | Out-Null

# ---------------------------------------------------------------- frontend
if (-not $SkipFrontend) {
    Write-Step "Building the React frontend"
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if (-not $npm) { throw "npm.cmd was not found on PATH." }
    Push-Location (Join-Path $Root "frontend")
    try {
        if (-not (Test-Path "node_modules")) {
            & $npm.Source install --no-audit --no-fund
            if ($LASTEXITCODE -ne 0) { throw "npm install failed." }
        }
        & $npm.Source run build
        if ($LASTEXITCODE -ne 0) { throw "Frontend build failed." }
    }
    finally {
        Pop-Location
    }
}

# --------------------------------------------------------------- artwork
Write-Step "Generating application artwork"
& $Python (Join-Path $Root "desktop\make_assets.py")
if ($LASTEXITCODE -ne 0) { throw "Artwork generation failed." }

# --------------------------------------------------------------- tesseract
Write-Step "Staging the portable OCR engine"
if (Test-Path -LiteralPath $Payload) {
    Remove-Item -LiteralPath $Payload -Recurse -Force
}
New-Item -ItemType Directory -Force -Path (Join-Path $Payload "tessdata"), (Join-Path $Payload "doc") | Out-Null

$TessSource = Join-Path $Root "tools\tesseract"
Copy-Item -LiteralPath (Join-Path $TessSource "tesseract.exe") -Destination $Payload -Force
Get-ChildItem -LiteralPath $TessSource -Filter "*.dll" -File | Copy-Item -Destination $Payload -Force
foreach ($language in @("eng.traineddata", "ben.traineddata", "chi_sim.traineddata", "osd.traineddata",
                        "eng.user-patterns", "eng.user-words", "pdf.ttf")) {
    $source = Join-Path $TessSource "tessdata\$language"
    if (Test-Path -LiteralPath $source) {
        Copy-Item -LiteralPath $source -Destination (Join-Path $Payload "tessdata") -Force
    }
}
if (Test-Path -LiteralPath (Join-Path $TessSource "doc\LICENSE")) {
    Copy-Item -LiteralPath (Join-Path $TessSource "doc\LICENSE") -Destination (Join-Path $Payload "doc") -Force
}
# Renderer configs are required for TSV/PDF/HOCR output.  Without them the
# engine still runs but emits plain text, which the TSV parser cannot read.
foreach ($folder in @("configs", "tessconfigs")) {
    $source = Join-Path $TessSource "tessdata\$folder"
    if (Test-Path -LiteralPath $source) {
        Copy-Item -LiteralPath $source -Destination (Join-Path $Payload "tessdata") -Recurse -Force
    }
}

Push-Location $Payload
try {
    $versionText = (& ".\tesseract.exe" --version 2>&1 | Out-String)
    $languages = (& ".\tesseract.exe" --list-langs 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0) { throw "The staged Tesseract engine failed to start." }
    Write-Host $versionText.Trim()
    Write-Host ($languages.Trim() -replace "`r?`n", ", ")
}
finally {
    Pop-Location
}

# --------------------------------------------------------------- pyinstaller
Write-Step "Freezing the desktop application (PyInstaller)"
& $Python -m PyInstaller --noconfirm --clean --log-level INFO `
    --distpath $Dist --workpath (Join-Path $Build "work") `
    (Join-Path $Root "desktop\BPI.spec")
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }
$BuiltExe = Join-Path $Dist "BPI\BPI.exe"
Assert-Path $BuiltExe "Frozen executable"

# --------------------------------------------------------------- portable
Write-Step "Assembling the portable edition"
if (Test-Path -LiteralPath $Portable) {
    Remove-Item -LiteralPath $Portable -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Portable | Out-Null
Copy-Item -Path (Join-Path $Dist "BPI\*") -Destination $Portable -Recurse -Force
New-Item -ItemType File -Path (Join-Path $Portable "portable.flag") -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $Root "docs\PORTABLE-README.txt") -Destination (Join-Path $Portable "README-PORTABLE.txt") -Force
Copy-Item -LiteralPath (Join-Path $Root "docs\WINDOWS-README.txt") -Destination (Join-Path $Portable "WINDOWS-README.txt") -Force
Copy-Item -LiteralPath (Join-Path $Root "THIRD-PARTY-NOTICES.txt") -Destination $Portable -Force

# --------------------------------------------------------------- installer
$SetupExe = Join-Path $Release "BPI-Setup-$Version.exe"
if (-not $SkipInstaller) {
    Write-Step "Compiling the Windows installer"
    $isccCandidates = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"),
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        "C:\Program Files\Inno Setup 6\ISCC.exe"
    )
    $iscc = $isccCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if (-not $iscc) {
        $command = Get-Command ISCC.exe -ErrorAction SilentlyContinue
        if ($command) { $iscc = $command.Source }
    }
    if (-not $iscc) {
        throw "Inno Setup 6 (ISCC.exe) was not found. Install it with: winget install JRSoftware.InnoSetup"
    }
    if (Test-Path -LiteralPath $SetupExe) { Remove-Item -LiteralPath $SetupExe -Force }
    & $iscc /Qp (Join-Path $Root "installer\BPI.iss")
    if ($LASTEXITCODE -ne 0) { throw "Inno Setup compilation failed." }
    Assert-Path $SetupExe "Installer"
}
else {
    Write-Host "Skipping installer compilation by request."
}

# --------------------------------------------------------------- build info
Write-Step "Writing build manifest"
$exeHash = (Get-FileHash -LiteralPath $BuiltExe -Algorithm SHA256).Hash
$exeSize = (Get-Item -LiteralPath $BuiltExe).Length
$installerHash = if (Test-Path -LiteralPath $SetupExe) { (Get-FileHash -LiteralPath $SetupExe -Algorithm SHA256).Hash } else { "not built" }
$installerSize = if (Test-Path -LiteralPath $SetupExe) { (Get-Item -LiteralPath $SetupExe).Length } else { 0 }
$portableFiles = (Get-ChildItem -LiteralPath $Portable -Recurse -File | Measure-Object).Count
$portableBytes = (Get-ChildItem -LiteralPath $Portable -Recurse -File | Measure-Object -Property Length -Sum).Sum

$buildInfo = @(
    "Business Proof Intelligence $Version",
    "Windows x64 desktop release",
    "",
    "Built (UTC): $([DateTime]::UtcNow.ToString('yyyy-MM-dd HH:mm:ss'))",
    "Build host: $env:COMPUTERNAME",
    "Python: $(& $Python --version 2>&1)",
    "Node: $(& npm.cmd --version 2>&1)",
    "",
    "Portable files: $portableFiles",
    ("Portable size: {0:N1} MB" -f ($portableBytes / 1MB)),
    ("BPI.exe size: {0:N1} MB" -f ($exeSize / 1MB)),
    "BPI.exe SHA-256: $exeHash",
    ("Installer size: {0:N1} MB" -f ($installerSize / 1MB)),
    "Installer SHA-256: $installerHash",
    "",
    "OCR: bundled Tesseract 5.4 (eng, ben, chi_sim, osd)",
    "UI: Edge WebView2 desktop window, local FastAPI engine",
    "Data (portable): beside BPI.exe",
    "Data (installed): %LOCALAPPDATA%\Business Proof Intelligence",
    ""
)
$buildInfo | Set-Content -LiteralPath (Join-Path $Portable "BUILD-INFO.txt") -Encoding UTF8

# --------------------------------------------------------------- package
Write-Step "Assembling the submission package"
if (Test-Path -LiteralPath $Package) {
    Remove-Item -LiteralPath $Package -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Package | Out-Null
Copy-Item -LiteralPath $Portable -Destination $Package -Recurse -Force
if (Test-Path -LiteralPath $SetupExe) {
    Copy-Item -LiteralPath $SetupExe -Destination $Package -Force
}
Copy-Item -LiteralPath (Join-Path $Root "docs\SUBMISSION-README.txt") -Destination (Join-Path $Package "README-FIRST.txt") -Force
Copy-Item -LiteralPath (Join-Path $Portable "BUILD-INFO.txt") -Destination $Package -Force

if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }
$sevenZip = Join-Path $Root "tools\7zip\Files\7-Zip\7z.exe"
Push-Location $Package
try {
    if (Test-Path -LiteralPath $sevenZip) {
        & $sevenZip a -tzip -mx=5 -mmt=on $ZipPath "*" | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "7-Zip packaging failed." }
    }
    else {
        Compress-Archive -Path * -DestinationPath $ZipPath -CompressionLevel Optimal -Force
    }
}
finally {
    Pop-Location
}

# --------------------------------------------------------------- checksums
$zipHash = (Get-FileHash -LiteralPath $ZipPath -Algorithm SHA256).Hash
@(
    "Business Proof Intelligence $Version",
    "BPI.exe SHA-256: $exeHash",
    "Installer SHA-256: $installerHash",
    "Submission ZIP SHA-256: $zipHash",
    ""
) | Set-Content -LiteralPath (Join-Path $Release "SHA256SUMS.txt") -Encoding UTF8

Write-Step "Release complete"
Write-Host ("Portable:  {0}" -f $Portable)
if (Test-Path -LiteralPath $SetupExe) { Write-Host ("Installer: {0}" -f $SetupExe) }
Write-Host ("ZIP:       {0} ({1:N1} MB)" -f $ZipPath, ((Get-Item -LiteralPath $ZipPath).Length / 1MB))
Write-Host ("SHA-256:   {0}" -f $zipHash)
