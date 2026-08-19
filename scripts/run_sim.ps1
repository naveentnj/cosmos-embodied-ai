# PowerShell script to launch Cosmos Robotics Lab in Isaac Sim
param (
    [string]$Robot = "agibot_g1",
    [string]$Policy = "cosmos",
    [string]$Task = "banana_in_bowl",
    [int]$Episodes = 1,
    [int]$MaxSteps = 500,
    [string]$IsaacSimBat = "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat"
)

Write-Host "=================================================================" -ForegroundColor Green
Write-Host "  COSMOS ROBOTICS LAB - LAUNCHING ISAAC SIM SIMULATION" -ForegroundColor Green
Write-Host "=================================================================" -ForegroundColor Green
Write-Host "  Robot:     $Robot"
Write-Host "  Policy:    $Policy"
Write-Host "  Task:      $Task"
Write-Host "  Episodes:  $Episodes"
Write-Host "=================================================================" -ForegroundColor Green

$env:PYTHONIOENCODING = "utf-8"

if (Test-Path $IsaacSimBat) {
    & $IsaacSimBat run.py --robot $Robot --policy $Policy --task $Task --episodes $Episodes --max-steps $MaxSteps
} else {
    python run.py --robot $Robot --policy $Policy --task $Task --episodes $Episodes --max-steps $MaxSteps
}
