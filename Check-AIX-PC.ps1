# Read-only hardware and local-service report. No installs or model downloads.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
try {
    $system = Get-CimInstance Win32_ComputerSystem
    $os = Get-CimInstance Win32_OperatingSystem
    $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
    $displays = @(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name)
    $gpuRows = @()
    $smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if ($smi) {
        $csv = @(& $smi.Source --query-gpu=name,memory.total,driver_version --format=csv,noheader,nounits 2>$null)
        if ($LASTEXITCODE -eq 0) {
            foreach ($line in $csv) {
                $fields = $line -split ','
                if ($fields.Count -ge 3) {
                    $gpuRows += [ordered]@{name=$fields[0].Trim();vram_mib=$fields[1].Trim();driver=$fields[2].Trim()}
                }
            }
        }
    }
    $pythonVersion = 'not found'
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $pythonVersion = (& py -3 --version 2>&1 | Out-String).Trim()
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $pythonVersion = (& python --version 2>&1 | Out-String).Trim()
    }
    $services = @()
    foreach ($port in @(8188,8000)) {
        try {
            $stats = Invoke-RestMethod -Uri "http://127.0.0.1:$port/system_stats" -TimeoutSec 2
            $services += [ordered]@{port=$port;reachable=$true;devices=@($stats.devices | Select-Object name,type,vram_total,vram_free)}
        } catch {
            $services += [ordered]@{port=$port;reachable=$false}
        }
    }
    $drive = Get-PSDrive -Name (Get-Item $PSScriptRoot).PSDrive.Name
    $report = [ordered]@{
        report_version=1
        generated_at=(Get-Date).ToUniversalTime().ToString('o')
        os=$os.Caption
        cpu=$cpu.Name
        ram_gib=[math]::Round($system.TotalPhysicalMemory / 1GB,1)
        disk_free_gib=[math]::Round($drive.Free / 1GB,1)
        display_adapters=$displays
        nvidia_gpus=$gpuRows
        python=$pythonVersion
        git_installed=[bool](Get-Command git -ErrorAction SilentlyContinue)
        comfyui=$services
    }
    $reports = Join-Path $PSScriptRoot 'reports'
    New-Item -ItemType Directory -Path $reports -Force | Out-Null
    $output = Join-Path $reports 'aix-pc-report.json'
    $json = $report | ConvertTo-Json -Depth 6
    Set-Content -Path $output -Value $json -Encoding UTF8
    Write-Host $json
    Write-Host ''
    Write-Host 'Report saved to reports\aix-pc-report.json. Attach it to the chat.' -ForegroundColor Green
    Read-Host 'Press Enter to close'
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}
