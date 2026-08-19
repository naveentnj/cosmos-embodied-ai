# Cosmos Edge Model & Robotic Arm (Franka Panda) Launch Commands

Run these commands in two separate **PowerShell** windows to launch the **Franka Emika Panda (8-DoF)** simulation with the **NVIDIA Cosmos 3 Edge World Action Model (WAM)**.

---

## Terminal 1: Start the Policy Server
Open your first terminal and run:

```powershell
# 1. Navigate into the cosmos-framework directory
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-framework"

# 2. Set environment variables
$env:COSMOS_TRAINING="False"
$env:HF_HOME="D:\Robotics and Physical AI\CosmosLearning\WAE_Model"

# 3. Start the policy server (8-DoF DROID domain)
& ".\.venv\Scripts\python.exe" -m cosmos_framework.scripts.action_policy_server_robolab --checkpoint-path "D:\Robotics and Physical AI\CosmosLearning\COSMOS_Egde_Model" --port 8000 --format-prompt-as-json True
```

*(Wait until it says "server listening on 0.0.0.0:8000" before proceeding).*

---

## Terminal 2: Start the Robotic Arm Simulation
Open a **new** separate terminal window and run:

```powershell
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-embodied-ai"
$env:PYTHONIOENCODING="utf-8"

& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py --robot franka_panda --task banana_in_bowl
```

---

## Other Tasks:
- **Cylinder Pick & Place:** `--task pick_place`
- **Object Reaching & Stacking:** `--task object_reaching`
