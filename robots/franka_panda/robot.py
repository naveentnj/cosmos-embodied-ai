# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Franka Emika Panda 8-DoF Robotic Arm Implementation."""

from __future__ import annotations

import os
import numpy as np
from typing import Any, Dict, List, Optional
import torch

from robots.base_robot import BaseRobot, JointState, EndEffectorState


class FrankaPandaRobot(BaseRobot):
    """Franka Emika Panda 7-DoF Arm + 1-DoF Gripper (8-DoF Control Space)."""

    def __init__(self, config: Dict[str, Any], stage: Any = None, asset_root: Optional[str] = None):
        super().__init__(config, stage)
        self.asset_root = asset_root or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self._jname_to_idx: Dict[str, int] = {}
        self._prim_path = "/World/Franka_Panda"

    def build_articulation_cfg(self) -> Any:
        try:
            import isaaclab.sim as sim_utils
            from isaaclab.assets import ArticulationCfg
            from isaaclab.actuators import ImplicitActuatorCfg
            from isaaclab.utils.assets import ISAACLAB_NUCLEUS_DIR
        except ImportError:
            return None

        # Standard Franka USD in Isaac Sim / Nucleus or local
        usd_rel_path = self.config.get("assets", {}).get("usd_relative_path", "")
        usd_full_path = os.path.join(self.asset_root, usd_rel_path)

        if os.path.exists(usd_full_path):
            spawn_cfg = sim_utils.UsdFileCfg(
                usd_path=usd_full_path,
                rigid_props=sim_utils.RigidBodyPropertiesCfg(disable_gravity=False),
                articulation_props=sim_utils.ArticulationRootPropertiesCfg(enabled_self_collisions=False),
            )
        else:
            spawn_cfg = sim_utils.UsdFileCfg(
                usd_path=f"{ISAACLAB_NUCLEUS_DIR}/Robots/FrankaEmika/panda_instanceable.usd",
                rigid_props=sim_utils.RigidBodyPropertiesCfg(disable_gravity=False),
                articulation_props=sim_utils.ArticulationRootPropertiesCfg(enabled_self_collisions=False),
            )

        return ArticulationCfg(
            prim_path=self._prim_path,
            spawn=spawn_cfg,
            init_state=ArticulationCfg.InitialStateCfg(
                pos=(0.0, 0.0, 0.0),
                joint_pos=self.config.get("default_joint_positions", {}),
            ),
            actuators={
                "arm": ImplicitActuatorCfg(
                    joint_names_expr=["panda_joint[1-7]"],
                    stiffness=400.0,
                    damping=40.0,
                ),
                "gripper": ImplicitActuatorCfg(
                    joint_names_expr=["panda_finger_joint.*"],
                    stiffness=200.0,
                    damping=20.0,
                ),
            },
        )

    def load(self, stage: Any = None) -> Any:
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
        if self._articulation is not None:
            self._articulation.reset()
            self._cache_joint_indices()

    def _cache_joint_indices(self) -> None:
        if self._articulation is not None and not self._jname_to_idx:
            self._jname_to_idx = {name: i for i, name in enumerate(self._articulation.joint_names)}

    def get_joint_state(self) -> JointState:
        if self._articulation is None:
            return JointState(names=[], positions=np.zeros(0))
        self._cache_joint_indices()
        pos = self._articulation.data.joint_pos[0].cpu().numpy()
        vel = self._articulation.data.joint_vel[0].cpu().numpy() if hasattr(self._articulation.data, "joint_vel") else None
        return JointState(names=list(self._articulation.joint_names), positions=pos, velocities=vel)

    def get_end_effector_state(self, name: str = "primary") -> EndEffectorState:
        return EndEffectorState(
            name=name,
            position=np.array([0.4, 0.0, 0.3]),
            orientation=np.array([1.0, 0.0, 0.0, 0.0]),
            gripper_state=1.0
        )

    def apply_action(self, action: np.ndarray) -> None:
        """Apply 8D action (7 arm + 1 gripper)."""
        if self._articulation is None:
            return
        self._cache_joint_indices()
        num_joints = self._articulation.num_joints
        full_action = np.zeros(num_joints, dtype=np.float32)

        if len(action) >= 7:
            # First 7 are arm joints
            for i in range(7):
                jname = f"panda_joint{i+1}"
                ridx = self._jname_to_idx.get(jname, i)
                if ridx < num_joints:
                    full_action[ridx] = action[i]

        if len(action) >= 8:
            grip_val = float(action[7]) * 0.04
            for jname in ["panda_finger_joint1", "panda_finger_joint2"]:
                ridx = self._jname_to_idx.get(jname)
                if ridx is not None and ridx < num_joints:
                    full_action[ridx] = grip_val

        action_tensor = torch.tensor(
            full_action, dtype=torch.float32, device=self._articulation.device
        ).unsqueeze(0)
        self._articulation.set_joint_position_target(action_tensor)
        self._articulation.write_data_to_sim()

    def get_observation(self) -> Dict[str, Any]:
        state = self.get_joint_state()
        joints_obs = np.zeros(8, dtype=np.float32)
        n = min(len(state.positions), 8)
        if n > 0:
            joints_obs[:n] = state.positions[:n]
        return {
            "joint_position": joints_obs,
            "gripper_position": np.array([[1.0]], dtype=np.float32),
            "timestamp": state.timestamp
        }
