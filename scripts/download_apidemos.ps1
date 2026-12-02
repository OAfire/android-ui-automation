[CmdletBinding()]
param(
    [string]$Destination = (Join-Path $PSScriptRoot '..\apps\ApiDemos-debug.apk')
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$releaseUrl = 'https://github.com/appium/android-apidemos/releases/download/v6.0.18/ApiDemos-debug.apk'
$expectedSha256 = 'a9eecf37b26cd084855c530db81c2bb1b91f4c1b095a04f47aa7c20e2791f686'
$destinationPath = [System.IO.Path]::GetFullPath($Destination)
$destinationDirectory = Split-Path -Parent $destinationPath
$temporaryPath = "$destinationPath.download"

New-Item -ItemType Directory -Force -Path $destinationDirectory | Out-Null

try {
    Invoke-WebRequest -Uri $releaseUrl -OutFile $temporaryPath
    $actualSha256 = (Get-FileHash -LiteralPath $temporaryPath -Algorithm SHA256).Hash.ToLowerInvariant()

    if ($actualSha256 -ne $expectedSha256) {
        throw "SHA-256 mismatch for ApiDemos v6.0.18. Expected $expectedSha256, got $actualSha256."
    }

    Move-Item -LiteralPath $temporaryPath -Destination $destinationPath -Force
    Write-Output "Verified ApiDemos v6.0.18: $destinationPath"
    Write-Output "SHA-256: $actualSha256"
}
finally {
    if (Test-Path -LiteralPath $temporaryPath) {
        Remove-Item -LiteralPath $temporaryPath -Force
    }
}
