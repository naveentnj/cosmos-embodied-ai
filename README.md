# Cosmos Robotics Lab

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-brightgreen.svg)](https://python.org)
[![Isaac Sim](https://img.shields.io/badge/Isaac%20Sim-5.1.0-orange.svg)](https://developer.nvidia.com/isaac-sim)
[![Isaac Lab](https://img.shields.io/badge/Isaac%20Lab-Supported-purple.svg)](https://isaac-sim.github.io/IsaacLab/)
[![NVIDIA Cosmos](https://img.shields.io/badge/NVIDIA-Cosmos%203%20Edge%20WAM-76B900.svg)](https://github.com/NVIDIA/Cosmos)

**Cosmos Robotics Lab** is a modular, plug-and-play Physical AI experimentation and policy evaluation framework. It enables unified evaluation of **NVIDIA Cosmos 3 Edge World Action Models (WAM)** and **NVIDIA Cosmos Reason (Cosmos-Reason2-2B VLA)** foundation models across heterogeneous humanoid robots (**AgiBot G1**, **Unitree G1**, **Unitree H1-2**, **Fourier GR-1**) and robotic arms (**Franka Emika Panda**) in **NVIDIA Isaac Sim 5.1 & Isaac Lab**.

---

## 🌟 Key Features

* **Plug-and-Play Multi-Robot Architecture:** Seamlessly switch between humanoids and robotic arms (`--robot agibot_g1`, `--robot unitree_g1`, `--robot unitree_h1_2`, `--robot fourier_gr1`, `--robot franka_panda`) without modifying the core simulation loop.
* **NVIDIA Cosmos 3 Edge WAM & Reason VLA Integration:** Built-in MsgPack / WebSocket client supporting open-loop 32-step trajectory prediction from **Cosmos 3 Edge (World Action Model)** and reasoning-guided trajectories from **Cosmos Reason (Cosmos-Reason2-2B VLA)**.
* **Declarative Joint Mapping Engine:** Bijective and projective kinematic transformations between Cosmos 29D/8D action spaces and physical robot joints.
* **Standardized Multi-Modal Observations:** Automatic camera RGB capture, joint state buffering, and prompt embedding for Vision-Language-Action policies.
* **Automated Benchmark Metrics:** Automated JSON metric collection for success rates, trajectory smoothness, joint limit violations, and inference latencies.

---

## 🏗️ System Architecture

```mermaid
graph TD
    CLI["CLI / User Configuration (run.py)"] --> RR["RobotRegistry"]
    CLI --> PR["PolicyRegistry"]
    CLI --> TR["TaskRegistry"]

    subgraph Simulation & Policy Loop
        Env["Isaac Sim Environment"] --> |Sensor RGB & States| Obs["ObservationAdapter"]
        Obs --> |Observation Payload| Pol["Cosmos 3 Edge Policy (WAM)"]
        Pol --> |32-Step Action Trajectory| Act["ActionAdapter & JointMapping"]
        Act --> |Target Joint Positions| Robot["Robot Actuators"]
        Robot --> |Physics Step| Env
    end

    CLI --> Env
    CLI --> Eval["Benchmark Evaluator"]
    Eval --> Results["JSON Metric Reports"]
```

---

## 🤖 Supported Robot Platforms

| Robot ID | Platform Name | Manufacturer | Type | Total Joints | Active DoF | Action Space | Status |
|---|---|---|---|---|---|---|---|
| `agibot_g1` | **AgiBot G1 Omnipicker** | AgiBot / AgiBot-World | Dual-Arm Torso | 34 | 29 | `cosmos_agibot_29d` | **AVAILABLE (Verified)** 🟢 |
| `unitree_g1` | **Unitree G1** | Unitree Robotics | Full Humanoid | 29 | 29 | `unitree_g1_29d` | **AVAILABLE** 🟢 |
| `unitree_h1_2` | **Unitree H1-2** | Unitree Robotics | Full Humanoid | 27 | 27 | `unitree_h1_27d` | **AVAILABLE** 🟢 |
| `fourier_gr1` | **Fourier GR-1 (R1)** | Fourier Intelligence | Full Humanoid | 32 | 28 | `fourier_gr1_28d` | **AVAILABLE** 🟢 |
| `franka_panda` | **Franka Emika Panda** | Franka Robotics | Manipulator Arm | 9 | 8 | `droid_8d` | **AVAILABLE (Verified)** 🟢 |

---

## 📋 Benchmark Manipulation Tasks

* **`banana_in_bowl` (BananaInBowlTask):** Dual-arm or single-arm pick-and-place of a banana into a bowl.
* **`pick_place` (PickPlaceTask):** Precision pick-and-place of colored cylindrical objects.
* **`object_reaching` (ObjectReachingTask):** Multi-object reaching and stacking (Rubik's cubes & blocks).

---

## 🚀 Quick Start Guide

### Step 1: Clone the Repository
```bash
git clone https://github.com/naveentnj/cosmos-embodied-ai.git
cd cosmos-embodied-ai
```

### Step 2: Start the Policy Server (Terminal 1)
In your first terminal, start the NVIDIA Cosmos 3 Edge Policy Server:

```powershell
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-framework"
$env:COSMOS_TRAINING="False"
$env:HF_HOME="D:\Robotics and Physical AI\CosmosLearning\WAE_Model"

& ".\.venv\Scripts\python.exe" -m cosmos_framework.scripts.action_policy_server_robolab `
    --checkpoint-path "D:\Robotics and Physical AI\CosmosLearning\COSMOS_Egde_Model" `
    --domain-name agibotworld `
    --action-dim 29 `
    --port 8000 `
    --format-prompt-as-json True
```

### Step 3: Run the 3D Simulation Client (Terminal 2)

#### AgiBot G1 Omnipicker Humanoid:
```powershell
cd "d:\Robotics and Physical AI\CosmosLearning\cosmos-embodied-ai"
$env:PYTHONIOENCODING="utf-8"

& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py `
    --robot agibot_g1 `
    --task banana_in_bowl
```

#### Unitree G1 (29-DoF):
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py `
    --robot unitree_g1 `
    --task banana_in_bowl
```

#### Unitree H1-2 (27-DoF):
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py `
    --robot unitree_h1_2 `
    --task banana_in_bowl
```

#### Fourier GR-1 (R1 Humanoid):
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py `
    --robot fourier_gr1 `
    --task banana_in_bowl
```

#### Franka Emika Panda Arm (8-DoF):
```powershell
& "C:\isaac-sim\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" run.py `
    --robot franka_panda `
    --task banana_in_bowl
```

---

## 🔍 CLI Inspection Commands

You can inspect all available robots, tasks, and policies without launching the simulator:

```powershell
python run.py --list-robots
python run.py --list-tasks
python run.py --list-policies
```

---

## 📊 Evaluation & Metric Output

Evaluation results are automatically persisted in JSON format under `results/<robot_id>/<task_id>/`:

```json
{
  "episode_id": 1,
  "robot_id": "agibot_g1",
  "policy_id": "cosmos",
  "task_id": "banana_in_bowl",
  "success": true,
  "total_steps": 500,
  "mean_inference_latency_ms": 34.2,
  "mean_action_norm": 3.21,
  "joint_limit_violations": 0
}
```

---

## 🧩 Adding a New Robot Platform

Adding a new robot is completely modular and requires zero modifications to the simulation loop:
1. Create `robots/<my_robot>/config.yaml` with kinematics, DoF, and joint limits.
2. Implement `robots/<my_robot>/robot.py` extending `BaseRobot`.
3. Add declarative mapping in `adapters/joint_mapping.py`.
4. Register the robot in `adapters/robot_registry.py`.

---

## 📚 Official References & Upstream Repositories

1. **NVIDIA Cosmos:** [github.com/NVIDIA/Cosmos](https://github.com/NVIDIA/Cosmos)
2. **NVIDIA Isaac Lab:** [github.com/isaac-sim/IsaacLab](https://github.com/isaac-sim/IsaacLab)
3. **AgiBot World / GenieSimAssets:** [github.com/OpenDriveLab/AgiBot-World](https://github.com/OpenDriveLab/AgiBot-World) & [huggingface.co/datasets/agibot-world/GenieSimAssets](https://huggingface.co/datasets/agibot-world/GenieSimAssets)
4. **Unitree Robotics Isaac Lab:** [github.com/unitreerobotics/unitree_sim_isaaclab](https://github.com/unitreerobotics/unitree_sim_isaaclab)
5. **Fourier Intelligence GR-1:** [github.com/FFTAI/Wiki-GRx-Models](https://github.com/FFTAI/Wiki-GRx-Models)

---

## 📄 License
This repository is licensed under the [Apache License 2.0](LICENSE).
