# PowerShell script to launch NVIDIA Cosmos 3 Edge WAM Policy Server
param (
    [string]$CheckpointPath = "D:\Robotics and Physical AI\CosmosLearning\COSMOS_Egde_Model",
    [string]$HuggingFaceCache = "D:\Robotics and Physical AI\CosmosLearning\WAE_Model",
    [string]$DomainName = "agibotworld",
    [int]$ActionDim = 29,
    [int]$Port = 8000,
    [string]$ServerPythonPath = "D:\Robotics and Physical AI\CosmosLearning\cosmos-framework\.venv\Scripts\python.exe"
)

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  LAUNCHING NVIDIA COSMOS 3 EDGE POLICY SERVER" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  Domain:      $DomainName"
Write-Host "  Action Dim:  $ActionDim"
Write-Host "  Port:        $Port"
Write-Host "  Checkpoint:  $CheckpointPath"
Write-Host "=================================================================" -ForegroundColor Cyan

$env:COSMOS_TRAINING = "False"
$env:HF_HOME = $HuggingFaceCache

if (Test-Path $ServerPythonPath) {
    & $ServerPythonPath -m cosmos_framework.scripts.action_policy_server_robolab `
        --checkpoint-path $CheckpointPath `
        --domain-name $DomainName `
        --action-dim $ActionDim `
        --port $Port `
        --format-prompt-as-json True
} else {
    python -m cosmos_framework.scripts.action_policy_server_robolab `
        --checkpoint-path $CheckpointPath `
        --domain-name $DomainName `
        --action-dim $ActionDim `
        --port $Port `
        --format-prompt-as-json True
}
