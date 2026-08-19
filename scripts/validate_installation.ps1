# PowerShell script to validate environment dependencies and imports
Write-Host "Checking Cosmos Robotics Lab dependencies..." -ForegroundColor Cyan

python -c "
import sys
import numpy
import yaml
import torch
print(f'Python: {sys.version.split()[0]}')
print(f'PyTorch: {torch.__version__} (CUDA Available: {torch.cuda.is_available()})')
if torch.cuda.is_available():
    print(f'CUDA Device: {torch.cuda.get_device_name(0)}')

from adapters.robot_registry import RobotRegistry
from tasks.task_registry import TaskRegistry
from policies.policy_registry import PolicyRegistry

print(f'Discoverable Robots: {RobotRegistry.list_ids()}')
print(f'Discoverable Tasks: {TaskRegistry.list_ids()}')
print(f'Discoverable Policies: {PolicyRegistry.list_ids()}')
print('All core modules validated successfully!')
"
