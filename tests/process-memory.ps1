param([Parameter(Mandatory)][int]$Runner)
$ErrorActionPreference = 'Stop'
# Only processes spawned by this Playwright session. Exclude unrelated browsers and the sampler.
$processes = Get-CimInstance -ClassName Win32_Process -Property Name,ProcessId,ParentProcessId -Filter "Name = 'msedge.exe' OR Name = 'chrome.exe' OR Name = 'headless_shell.exe' OR Name = 'node.exe'"
$tree = @($Runner)
do {
    $new = @($processes | Where-Object { $_.ParentProcessId -in $tree -and $_.ProcessId -notin $tree } | Select-Object -ExpandProperty ProcessId)
    $tree += $new
} while ($new.Count -gt 0)
$ids = @($processes | Where-Object { $_.ProcessId -in $tree -and $_.Name -ne 'node.exe' } | Select-Object -ExpandProperty ProcessId)
if ($ids.Count -eq 0) { throw 'Cannot find isolated Chromium process' }
$ram = @(Get-Process -Id $ids -ErrorAction SilentlyContinue)
$vram = @(Get-CimInstance -ClassName Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory | Where-Object { $_.Name -match '^pid_(\d+)_' -and [int]$Matches[1] -in $ids })
[pscustomobject]@{
    processes = $ram.Count
    gpuCounters = $vram.Count
    dedicated = ($vram | Measure-Object -Sum -Property DedicatedUsage).Sum
    shared = ($vram | Measure-Object -Sum -Property SharedUsage).Sum
    private = ($ram | Measure-Object -Sum -Property PrivateMemorySize64).Sum
    workingSet = ($ram | Measure-Object -Sum -Property WorkingSet64).Sum
} | ConvertTo-Json -Compress
