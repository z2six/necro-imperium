# One command: verify, build and check the signed store bundle and both APKs, then copy them to the alpha folder.
# Usage (PowerShell, from the source folder):  powershell -ExecutionPolicy Bypass -File tools\release.ps1
# Needs: Node 20+, JDK 17, Android SDK (platform 36, build-tools), android\local.properties with sdk.dir,
# UPLOAD_STORE_FILE / UPLOAD_STORE_PASSWORD / UPLOAD_KEY_ALIAS / UPLOAD_KEY_PASSWORD, HUB_KEY, VERIFY_PURCHASES,
# and the operator's google-services.json in android\src\prod and android\src\dev.
# Upload to the internal track is a later step: it needs the Play service account (operator request 2, task 6).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$expectedSha1 = '29:66:C7:98:6C:7B:09:A8:EB:87:A7:93:17:41:8E:38:90:97:B7:5A'   # upload key (not secret)
$gradle = Get-Content "$root\android\build.gradle" -Raw
$vn = [regex]::Match($gradle, "versionName '([^']+)'").Groups[1].Value
$vc = [regex]::Match($gradle, 'versionCode (\d+)').Groups[1].Value
$ver = $vn -replace '-alpha$', ''
Write-Host "== Necro Imperium $vn (versionCode $vc)"

if (-not (Test-Path "$root\game\.env")) { throw 'missing game\.env (Firebase web config; a copy is in C:\Programming\NecroImperium\alpha\firebase\game.env)' }
Push-Location "$root\game"
if (-not (Test-Path node_modules)) { npm ci; if ($LASTEXITCODE) { throw 'npm ci failed' } }
npm run verify; if ($LASTEXITCODE) { throw 'verify failed' }
Pop-Location

foreach ($f in 'prod', 'dev') { if (-not (Test-Path "$root\android\src\$f\google-services.json")) { throw "missing android\src\$f\google-services.json" } }
Push-Location "$root\android"
.\gradlew.bat --no-daemon clean assembleDevRelease assembleProdRelease bundleProdRelease
if ($LASTEXITCODE) { throw 'gradle build failed' }
Pop-Location

$sdk = ((Get-Content "$root\android\local.properties" | Where-Object { $_ -match '^sdk.dir=' }) -replace '^sdk.dir=', '') -replace '\\\\', '\' -replace '\\:', ':'
$bt = Get-ChildItem "$sdk\build-tools" | Sort-Object Name -Descending | Select-Object -First 1
$out = "C:\Programming\NecroImperium\alpha\apk-$ver"
New-Item -ItemType Directory -Force $out | Out-Null
$apkDev = Get-ChildItem "$root\android\build\outputs\apk\dev\release\*.apk" | Select-Object -First 1
$apkProd = Get-ChildItem "$root\android\build\outputs\apk\prod\release\*.apk" | Select-Object -First 1
$aab = Get-ChildItem "$root\android\build\outputs\bundle\prodRelease\*.aab" | Select-Object -First 1
Copy-Item $apkDev "$out\necro-imperium-$ver-dev.apk"; Copy-Item $apkProd "$out\necro-imperium-$ver-prod.apk"; Copy-Item $aab "$out\necro-imperium-$ver-prod.aab"

# checks: signer, package, version, target SDK
$certs = & "$($bt.FullName)\apksigner.bat" verify --print-certs "$out\necro-imperium-$ver-prod.apk"
$c = ($certs -join "`n").ToUpper().Replace(':', '')
if (-not $c.Contains($expectedSha1.Replace(':', ''))) { throw "prod APK is not signed with the upload key $expectedSha1" }
$badging = & "$($bt.FullName)\aapt2.exe" dump badging "$out\necro-imperium-$ver-prod.apk" | Select-Object -First 3
if (-not ($badging -match "name='com.necroimperium.game'")) { throw 'wrong package id' }
if (-not ($badging -match "versionCode='$vc'")) { throw 'wrong versionCode' }
if (-not (($badging -join ' ') -match "targetSdkVersion:'36'|platformBuildVersionCode='36'")) { Write-Warning 'could not confirm targetSdk 36 from badging' }
& jarsigner -verify "$out\necro-imperium-$ver-prod.aab" | Out-Null; if ($LASTEXITCODE) { throw 'bundle signature check failed' }
Write-Host "== OK: $out"
Get-ChildItem $out | Format-Table Name, Length
