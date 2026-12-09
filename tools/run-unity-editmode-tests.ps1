param(
    [string]$UnityEditorPath = $env:UNITY_EDITOR_PATH
)

$ErrorActionPreference = "Stop"
$repositoryRootPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if ([string]::IsNullOrWhiteSpace($UnityEditorPath) -or -not (Test-Path -LiteralPath $UnityEditorPath -PathType Leaf)) {
    throw "Set -UnityEditorPath or UNITY_EDITOR_PATH to the Unity 6000.4.1f1 editor executable."
}
$resultsDirectory = Join-Path $repositoryRootPath "artifacts/unity-tests"
New-Item -ItemType Directory -Force -Path $resultsDirectory | Out-Null
$runId = [guid]::NewGuid().ToString("N")
$resultsPath = Join-Path $resultsDirectory "editmode-$runId.xml"
$logPath = Join-Path $resultsDirectory "editmode-$runId.log"
$projectPath = Join-Path $repositoryRootPath "unity-app"
$unityArguments = @(
    "-batchmode", "-nographics", "-projectPath", ('"{0}"' -f $projectPath),
    "-runTests", "-testPlatform", "EditMode", "-testResults", ('"{0}"' -f $resultsPath),
    "-logFile", ('"{0}"' -f $logPath)
)
$unityProcess = Start-Process -FilePath $UnityEditorPath -ArgumentList $unityArguments -PassThru -WindowStyle Hidden
$unityProcess.WaitForExit()
if ($unityProcess.ExitCode -ne 0) {
    throw "Unity EditMode tests exited with code $($unityProcess.ExitCode). Log: $logPath"
}
if (-not (Test-Path -LiteralPath $resultsPath -PathType Leaf)) {
    throw "Unity did not produce a test result file. Log: $logPath"
}
[xml]$results = Get-Content -LiteralPath $resultsPath -Raw
$run = $results.'test-run'
if ([int]$run.total -le 0 -or $run.result -ne "Passed" -or [int]$run.failed -gt 0 -or [int]$run.inconclusive -gt 0) {
    throw "Unity EditMode tests were not clean. Results: $resultsPath"
}
Write-Host "Unity EditMode tests passed: total=$($run.total). Results: $resultsPath"
