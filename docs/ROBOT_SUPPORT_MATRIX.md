# Robot Support & Capability Matrix

Comprehensive overview of supported humanoid and manipulator platforms in **Cosmos Robotics Lab**.

| Robot ID | Platform Name | Manufacturer | Type | Total Joints | Active DoF | Action Space | Default Asset | Status |
|---|---|---|---|---|---|---|---|---|
| `agibot_g1` | **AgiBot G1 Omnipicker** | AgiBot / AgiBot-World | Humanoid Dual-Arm | 34 | 29 | `cosmos_agibot_29d` | USD (34.2 MB Embedded) | **AVAILABLE (Verified)** 🟢 |
| `unitree_g1` | **Unitree G1** | Unitree Robotics | Full Humanoid | 29 | 29 | `unitree_g1_29d` | URDF / USD | **AVAILABLE** 🟢 |
| `unitree_h1_2` | **Unitree H1-2** | Unitree Robotics | Full Humanoid | 27 | 27 | `unitree_h1_27d` | URDF / USD | **AVAILABLE** 🟢 |
| `fourier_gr1` | **Fourier GR-1 (R1)** | Fourier Intelligence | Full Humanoid | 32 | 28 | `fourier_gr1_28d` | URDF / USD | **AVAILABLE** 🟢 |
| `franka_panda` | **Franka Emika Panda** | Franka Robotics | 7-DoF Manipulator | 9 | 8 | `droid_8d` | USD (Isaac Nucleus) | **AVAILABLE (Verified)** 🟢 |

---

## Action Space Mapping Details

### 1. AgiBot G1 Omnipicker (29-DoF)
* **Domain:** `agibotworld`
* **Layout:**
  * `[0:7]`: Left Arm (`idx21_arm_l_joint1` to `idx27_arm_l_joint7`)
  * `[7:14]`: Right Arm (`idx61_arm_r_joint1` to `idx67_arm_r_joint7`)
  * `[14]`: Left Omnipicker Gripper (`idx31..idx49`)
  * `[15]`: Right Omnipicker Gripper (`idx71..idx89`)
  * `[16]`: Head Yaw (`idx11_head_joint1`)
  * `[17]`: Head Pitch (`idx12_head_joint2`)
  * `[18]`: Waist Pitch (`idx02_body_joint2`)
  * `[19]`: Waist Lift (`idx01_body_joint1`)
  * `[20:29]`: Reserved / padding

### 2. Unitree G1 (29-DoF)
* **Domain:** `unitree` / `agibotworld` (mapped)
* **Layout:**
  * `[0:1]`: Waist Pitch & Lift
  * `[2:3]`: Head Yaw & Pitch
  * `[4:11]`: Left Arm (7-DoF)
  * `[11:18]`: Right Arm (7-DoF)
  * `[18:20]`: Dex1 / Dex3 Hand Grippers
  * `[20:29]`: Leg Joints / Extended Hand DoFs

### 3. Unitree H1-2 (27-DoF)
* **Domain:** `unitree` (Projective mapping from Cosmos 29D)
* **Layout:**
  * `[0]`: Waist Yaw
  * `[1:3]`: Head Yaw & Pitch
  * `[3:10]`: Left Arm (7-DoF)
  * `[10:17]`: Right Arm (7-DoF)
  * `[17:27]`: Inspire 5-finger hands & legs

### 4. Fourier GR-1 (28-DoF)
* **Domain:** `fourier` (Projective mapping from Cosmos 29D)
* **Layout:**
  * `[0:2]`: Waist 3-DoF
  * `[3:5]`: Head 3-DoF
  * `[6:13]`: Left Arm 7-DoF
  * `[13:20]`: Right Arm 7-DoF
  * `[20:28]`: Leg & Ankle joints

### 5. Franka Emika Panda (8-DoF)
* **Domain:** `droid`
* **Layout:**
  * `[0:7]`: 7 Revolute arm joints (`panda_joint1..7`)
  * `[7]`: 1 Gripper width command (`panda_finger_joint1,2`)
