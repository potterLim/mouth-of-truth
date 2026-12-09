$ErrorActionPreference = "Stop"
$repositoryRootPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$distributionDirectoryPath = Join-Path $repositoryRootPath "dist/ci-assets"
$archivePath = Join-Path $distributionDirectoryPath "mouth-of-truth-ci-assets.tar.gz"
$checksumPath = "$archivePath.sha256"
$requiredAssetPaths = @(
    "python-engine/models/face/yolo26x_rafdb_best.pt",
    "python-engine/models/voice/best_wav2vec2_iemocap/config.json",
    "python-engine/models/voice/best_wav2vec2_iemocap/model.safetensors",
    "python-engine/models/voice/best_wav2vec2_iemocap/preprocessor_config.json",
    "unity-app/Assets/ThirdParty/Environment/DungeonModularPack",
    "unity-app/Assets/ThirdParty/Environment/DungeonModularPack.meta",
    "unity-app/Assets/ThirdParty/Environment/PersianCarpetUrp",
    "unity-app/Assets/ThirdParty/Environment/PersianCarpetUrp.meta"
)
foreach ($relativeAssetPath in $requiredAssetPaths) {
    if (-not (Test-Path -LiteralPath (Join-Path $repositoryRootPath $relativeAssetPath))) {
        throw "Required CI release asset is missing: $relativeAssetPath"
    }
}
$archivePaths = @($requiredAssetPaths)
$optionalWhisperPath = "python-engine/models/whisper/models--openai--whisper-tiny"
if (Test-Path -LiteralPath (Join-Path $repositoryRootPath $optionalWhisperPath)) {
    $archivePaths += $optionalWhisperPath
}
New-Item -ItemType Directory -Force -Path $distributionDirectoryPath | Out-Null
$temporaryArchivePath = Join-Path $distributionDirectoryPath ("ci-assets-" + [guid]::NewGuid().ToString("N") + ".tar.gz")
& tar -czf $temporaryArchivePath -C $repositoryRootPath @archivePaths
if ($LASTEXITCODE -ne 0) {
    throw "CI asset packaging failed. Diagnostic archive: $temporaryArchivePath"
}
$archiveHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $temporaryArchivePath).Hash.ToLowerInvariant()
Move-Item -LiteralPath $temporaryArchivePath -Destination $archivePath -Force
[IO.File]::WriteAllText($checksumPath, "$archiveHash  mouth-of-truth-ci-assets.tar.gz`n", [Text.UTF8Encoding]::new($false))
Write-Host "Packaged CI release assets: $archivePath"
Write-Host "SHA-256: $archiveHash"
Write-Host "This archive includes licensed source assets. Keep it in private storage."
