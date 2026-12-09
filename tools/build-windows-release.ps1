param(
    [string]$UnityEditorPath = ""
)

$ErrorActionPreference = "Stop"

$scriptDirectoryPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$repositoryRootPath = Resolve-Path (Join-Path $scriptDirectoryPath "..")
$projectPath = Join-Path $repositoryRootPath "unity-app"

if ([string]::IsNullOrWhiteSpace($UnityEditorPath))
{
    $UnityEditorPath = $env:UNITY_EDITOR_PATH
}

if ([string]::IsNullOrWhiteSpace($UnityEditorPath))
{
    throw "Set -UnityEditorPath or UNITY_EDITOR_PATH to the Unity 6000.4.1f1 editor executable."
}

if ((Test-Path $UnityEditorPath) -eq $false)
{
    throw "Unity editor was not found at '$UnityEditorPath'. Set -UnityEditorPath to the Unity 6000.4.1f1 editor executable."
}

$logDirectoryPath = Join-Path $repositoryRootPath "artifacts/unity-build"
New-Item -ItemType Directory -Force -Path $logDirectoryPath | Out-Null
$logPath = Join-Path $logDirectoryPath "windows-build.log"
$unityArguments = @(
    "-batchmode", "-nographics", "-projectPath", ('"{0}"' -f $projectPath),
    "-quit", "-executeMethod", "MouthOfTruth.Editor.BuildWindowsReleaseEditor.Run",
    "-logFile", ('"{0}"' -f $logPath)
)
$unityProcess = Start-Process -FilePath $UnityEditorPath -ArgumentList $unityArguments -PassThru -WindowStyle Hidden
$unityProcess.WaitForExit()
if ($unityProcess.ExitCode -ne 0) {
    throw "Windows release build exited with code $($unityProcess.ExitCode). Log: $logPath"
}
Write-Host "Windows release build completed. Log: $logPath"
