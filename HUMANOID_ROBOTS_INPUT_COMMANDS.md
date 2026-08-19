# Cosmos Edge Model & Humanoid Robot Launch Commands

Run these commands in two separate **PowerShell** windows to launch the **Humanoid Robots (AgiBot G1, Unitree G1, Unitree H1-2, Fourier GR-1)** simulation with the **NVIDIA Cosmos 3 Edge World Action Model (WAM)**.

---

## Terminal 1: Start the Humanoid Policy Server
Open your first terminal and run these commands to start the Cosmos Edge 29D Humanoid model server:

```powershell
# 1. Navigate into the cosmos-framework directory
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-framework"

# 2. Set the necessary environment variables for PowerShell
$env:COSMOS_TRAINING="False"
$env:HF_HOME="D:\Robotics and Physical AI\CosmosLearning\WAE_Model"

# 3. Start the 29D humanoid policy server using the local CUDA Python executable
& ".\.venv\Scripts\python.exe" -m cosmos_framework.scripts.action_policy_server_robolab --checkpoint-path "D:\Robotics and Physical AI\CosmosLearning\COSMOS_Egde_Model" --domain-name agibotworld --action-dim 29 --port 8000 --format-prompt-as-json True
```

*(Wait until it says `[robolab-policy-server] ready domain='agibotworld' action_dim=29` and `server listening on 0.0.0.0:8000` before proceeding to the next step).*

---

## Terminal 2: Start the 3D Simulation Client
Open a **new** separate terminal window and launch any supported humanoid robot:

### Option A: Run AgiBot G1 Omnipicker (Default)
```powershell
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-embodied-ai"
$env:PYTHONIOENCODING="utf-8"

& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py --robot agibot_g1 --task banana_in_bowl
```

### Option B: Run Unitree G1 (29-DoF)
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py --robot unitree_g1 --task banana_in_bowl
```

### Option C: Run Unitree H1-2 (27-DoF)
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py --robot unitree_h1_2 --task banana_in_bowl
```

### Option D: Run Fourier GR-1 (R1)
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py --robot fourier_gr1 --task banana_in_bowl
```

---

## Other Tasks:
- **Cylinder Pick & Place:** `--task pick_place`
- **Object Reaching & Stacking:** `--task object_reaching`
