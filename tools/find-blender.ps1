# Locate Steam app 365670 without starting Steam or changing its settings.
$ErrorActionPreference = 'Stop'
$SteamPaths = @(
    (Get-ItemPropertyValue -LiteralPath 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction SilentlyContinue)
    (Get-ItemPropertyValue -LiteralPath 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' -Name InstallPath -ErrorAction SilentlyContinue)
    (Join-Path ${env:ProgramFiles(x86)} 'Steam')
) | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -Unique
foreach ($SteamRoot in $SteamPaths) {
    $List = Join-Path $SteamRoot 'steamapps\libraryfolders.vdf'
    $Libraries = @($SteamRoot)
    if (Test-Path -LiteralPath $List) {
        $Vdf = Get-Content -Raw -Encoding UTF8 -LiteralPath $List
        $Libraries += [regex]::Matches($Vdf, '"path"\s+"([^"]+)"') | ForEach-Object { $_.Groups[1].Value.Replace('\\','\') }
    }
    foreach ($Library in $Libraries) {
        $Manifest = Join-Path $Library 'steamapps\appmanifest_365670.acf'
        if (-not (Test-Path -LiteralPath $Manifest)) { continue }
        $Data = Get-Content -Raw -Encoding UTF8 -LiteralPath $Manifest
        $Folder = [regex]::Match($Data, '"installdir"\s+"([^"]+)"').Groups[1].Value
        if (-not $Folder) { continue }
        $Exe = Join-Path $Library "steamapps\common\$Folder\blender.exe"
        if (Test-Path -LiteralPath $Exe -PathType Leaf) {
            return (Get-Item -LiteralPath $Exe).FullName
        }
    }
}
throw 'Steam Blender app 365670 not found'
