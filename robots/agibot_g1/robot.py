# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""AgiBot G1 Omnipicker Humanoid Robot Implementation."""

from __future__ import annotations

import os
import numpy as np
from typing import Any, Dict, List, Optional
import torch

from robots.base_robot import BaseRobot, JointState, EndEffectorState


class AgiBotG1Robot(BaseRobot):
    """AgiBot G1 Omnipicker Dual-Arm Humanoid (34 physical joints, 29 active DoF)."""

    LEFT_GRIPPER_JOINTS = [
        "idx31_gripper_l_inner_joint1", "idx32_gripper_l_inner_joint3",
        "idx33_gripper_l_inner_joint4", "idx39_gripper_l_inner_joint0",
        "idx41_gripper_l_outer_joint1", "idx42_gripper_l_outer_joint3",
        "idx43_gripper_l_outer_joint4", "idx49_gripper_l_outer_joint0",
    ]

    RIGHT_GRIPPER_JOINTS = [
        "idx71_gripper_r_inner_joint1", "idx72_gripper_r_inner_joint3",
        "idx73_gripper_r_inner_joint4", "idx79_gripper_r_inner_joint0",
        "idx81_gripper_r_outer_joint1", "idx82_gripper_r_outer_joint3",
        "idx83_gripper_r_outer_joint4", "idx89_gripper_r_outer_joint0",
    ]

    def __init__(self, config: Dict[str, Any], stage: Any = None, asset_root: Optional[str] = None):
        super().__init__(config, stage)
        self.asset_root = asset_root or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self._jname_to_idx: Dict[str, int] = {}
        self._prim_path = "/World/G1_Robot"

    def build_articulation_cfg(self) -> Any:
        """Build Isaac Lab ArticulationCfg for AgiBot G1."""
        try:
            import isaaclab.sim as sim_utils
            from isaaclab.assets import ArticulationCfg
            from isaaclab.actuators import ImplicitActuatorCfg
        except ImportError:
            return None

        usd_rel_path = self.config.get("assets", {}).get(
            "usd_relative_path", "assets/GenieSimAssets/robot/G1_omnipicker/robot.usd"
        )
        usd_full_path = os.path.join(self.asset_root, usd_rel_path)

        cfg = ArticulationCfg(
            prim_path=self._prim_path,
            spawn=sim_utils.UsdFileCfg(
                usd_path=usd_full_path,
                rigid_props=sim_utils.RigidBodyPropertiesCfg(
                    disable_gravity=False,
                    max_depenetration_velocity=5.0,
                ),
                articulation_props=sim_utils.ArticulationRootPropertiesCfg(
                    enabled_self_collisions=False,
                    solver_position_iteration_count=12,
                    solver_velocity_iteration_count=2,
                ),
            ),
            init_state=ArticulationCfg.InitialStateCfg(
                pos=(0.0, 0.0, 1.05),
                joint_pos=self.config.get("default_joint_positions", {}),
            ),
            actuators={
                "left_arm": ImplicitActuatorCfg(
                    joint_names_expr=["idx2[1-7]_arm_l_joint.*"],
                    stiffness=self.config.get("control", {}).get("stiffness", {}).get("arms", 80.0),
                    damping=self.config.get("control", {}).get("damping", {}).get("arms", 10.0),
                ),
                "right_arm": ImplicitActuatorCfg(
                    joint_names_expr=["idx6[1-7]_arm_r_joint.*"],
                    stiffness=self.config.get("control", {}).get("stiffness", {}).get("arms", 80.0),
                    damping=self.config.get("control", {}).get("damping", {}).get("arms", 10.0),
                ),
                "head": ImplicitActuatorCfg(
                    joint_names_expr=["idx11_head_joint1", "idx12_head_joint2"],
                    stiffness=self.config.get("control", {}).get("stiffness", {}).get("head", 40.0),
                    damping=self.config.get("control", {}).get("damping", {}).get("head", 5.0),
                ),
                "waist": ImplicitActuatorCfg(
                    joint_names_expr=["idx01_body_joint1", "idx02_body_joint2"],
                    stiffness=self.config.get("control", {}).get("stiffness", {}).get("waist", 120.0),
                    damping=self.config.get("control", {}).get("damping", {}).get("waist", 20.0),
                ),
                "grippers": ImplicitActuatorCfg(
                    joint_names_expr=[".*_gripper_.*"],
                    stiffness=self.config.get("control", {}).get("stiffness", {}).get("grippers", 200.0),
                    damping=self.config.get("control", {}).get("damping", {}).get("grippers", 20.0),
                ),
            },
        )
        return cfg

    def load(self, stage: Any = None) -> Any:
        """Spawn and initialize the Articulation object."""
        if stage is not None:
            self.stage = stage
        cfg = self.build_articulation_cfg()
        if cfg is None:
            return None
        from isaaclab.assets import Articulation
        self._articulation = Articulation(cfg=cfg)
        self._is_loaded = True
        return self._articulation

    def reset(self, initial_pose: Optional[Dict[str, float]] = None) -> None:
        """Reset robot joint positions."""
        if self._articulation is not None:
            self._articulation.reset()
            self._cache_joint_indices()

    def _cache_joint_indices(self) -> None:
        """Cache name-to-index mapping for fast execution."""
        if self._articulation is not None and not self._jname_to_idx:
            self._jname_to_idx = {name: i for i, name in enumerate(self._articulation.joint_names)}

    def get_joint_state(self) -> JointState:
        """Read real joint positions and velocities."""
        if self._articulation is None:
            return JointState(names=[], positions=np.zeros(0))
        
        self._cache_joint_indices()
        pos = self._articulation.data.joint_pos[0].cpu().numpy()
        vel = self._articulation.data.joint_vel[0].cpu().numpy() if hasattr(self._articulation.data, "joint_vel") else None
        return JointState(
            names=list(self._articulation.joint_names),
            positions=pos,
            velocities=vel,
        )

    def get_end_effector_state(self, name: str = "primary") -> EndEffectorState:
        """Return end-effector pose."""
        # Default placeholder pose (can be queried from body states)
        return EndEffectorState(
            name=name,
            position=np.array([0.5, 0.0, 0.5]),
            orientation=np.array([1.0, 0.0, 0.0, 0.0]),
            gripper_state=1.0
        )

    def apply_action(self, action: np.ndarray) -> None:
        """Apply physical action vector to the 34 robot joints."""
        if self._articulation is None:
            return

        self._cache_joint_indices()
        num_joints = self._articulation.num_joints
        full_action = np.zeros(num_joints, dtype=np.float32)

        if len(action) == num_joints:
            full_action = action.astype(np.float32)
        else:
            # Map Cosmos 29D format
            # 0..6: left arm, 7..13: right arm, 14: left grip, 15: right grip, 16: head yaw, 17: head pitch, 18: waist pitch, 19: waist lift
            cosmos_to_usd = {
                0: "idx21_arm_l_joint1", 1: "idx22_arm_l_joint2", 2: "idx23_arm_l_joint3",
                3: "idx24_arm_l_joint4", 4: "idx25_arm_l_joint5", 5: "idx26_arm_l_joint6",
                6: "idx27_arm_l_joint7", 7: "idx61_arm_r_joint1", 8: "idx62_arm_r_joint2",
                9: "idx63_arm_r_joint3", 10: "idx64_arm_r_joint4", 11: "idx65_arm_r_joint5",
                12: "idx66_arm_r_joint6", 13: "idx67_arm_r_joint7", 16: "idx11_head_joint1",
                17: "idx12_head_joint2", 18: "idx02_body_joint2", 19: "idx01_body_joint1",
            }
            for c_idx, jname in cosmos_to_usd.items():
                if c_idx < len(action):
                    ridx = self._jname_to_idx.get(jname)
                    if ridx is not None:
                        full_action[ridx] = action[c_idx]

            # Grippers
            if len(action) > 14:
                lg = float(action[14]) * 0.5
                for jname in self.LEFT_GRIPPER_JOINTS:
                    ridx = self._jname_to_idx.get(jname)
                    if ridx is not None:
                        full_action[ridx] = lg

            if len(action) > 15:
                rg = float(action[15]) * 0.5
                for jname in self.RIGHT_GRIPPER_JOINTS:
                    ridx = self._jname_to_idx.get(jname)
                    if ridx is not None:
                        full_action[ridx] = rg

        action_tensor = torch.tensor(
            full_action, dtype=torch.float32, device=self._articulation.device
        ).unsqueeze(0)
        self._articulation.set_joint_position_target(action_tensor)
        self._articulation.write_data_to_sim()

    def get_observation(self) -> Dict[str, Any]:
        """Extract standard robot observation."""
        state = self.get_joint_state()
        joints_obs = np.zeros(28, dtype=np.float32)
        n = min(len(state.positions), 28)
        if n > 0:
            joints_obs[:n] = state.positions[:n]
        return {
            "joint_position": joints_obs,
            "gripper_position": np.array([[1.0]], dtype=np.float32),
            "timestamp": state.timestamp
        }
