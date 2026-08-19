# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Action Adapter: Frequency interpolation, limit enforcement, and trajectory smoothing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional
import numpy as np

from adapters.joint_mapping import JointMapping, get_joint_mapping_for_robot

InterpolationMethod = Literal["linear", "cubic"]


@dataclass
class ActionAdapterConfig:
    """Configuration for action adaptation pipeline."""
    robot_id: str = "agibot_g1"
    policy_fps: float = 15.0
    sim_fps: float = 50.0
    interpolation: InterpolationMethod = "linear"
    enforce_limits: bool = True
    max_joint_velocity: float = 2.5  # rad/s max change
    smoothing_factor: float = 0.0     # 0.0 = raw, >0.0 = exponential filter


class ActionAdapter:
    """Converts policy action trajectories into simulation-ready motor commands."""

    def __init__(self, config: Optional[ActionAdapterConfig] = None):
        self.config = config or ActionAdapterConfig()
        self.joint_mapping: JointMapping = get_joint_mapping_for_robot(self.config.robot_id)
        self.interpolation_ratio: float = self.config.sim_fps / self.config.policy_fps
        self._prev_action: Optional[np.ndarray] = None

    def adapt(
        self,
        raw_trajectory: np.ndarray,
        current_joint_state: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """Full pipeline:
        1. Convert action space via JointMapping (e.g. 29D -> robot layout)
        2. Interpolate frequency (policy_fps -> sim_fps)
        3. Enforce velocity and position limits
        4. Optional trajectory smoothing
        """
        raw_trajectory = np.asarray(raw_trajectory, dtype=np.float32)
        if raw_trajectory.ndim == 1:
            raw_trajectory = raw_trajectory[np.newaxis, :]

        # 1. Map to robot DoF layout
        robot_trajectory = self.joint_mapping.forward(raw_trajectory)

        # 2. Frequency Interpolation
        if abs(self.interpolation_ratio - 1.0) > 1e-3:
            robot_trajectory = self._interpolate(robot_trajectory)

        # 3. Limit enforcement
        if self.config.enforce_limits:
            robot_trajectory = self._enforce_limits(robot_trajectory, current_joint_state)

        # 4. Optional smoothing
        if self.config.smoothing_factor > 0.0 and self._prev_action is not None:
            alpha = self.config.smoothing_factor
            robot_trajectory[0] = (1 - alpha) * self._prev_action + alpha * robot_trajectory[0]

        if len(robot_trajectory) > 0:
            self._prev_action = robot_trajectory[-1].copy()

        return robot_trajectory

    def _interpolate(self, trajectory: np.ndarray) -> np.ndarray:
        """Interpolate trajectory from policy FPS to simulation FPS."""
        t_src = trajectory.shape[0]
        t_tgt = int(np.ceil(t_src * self.interpolation_ratio))
        n_dof = trajectory.shape[1]

        if t_src <= 1:
            return np.repeat(trajectory, t_tgt, axis=0)

        src_times = np.linspace(0.0, 1.0, t_src)
        tgt_times = np.linspace(0.0, 1.0, t_tgt)
        interp = np.zeros((t_tgt, n_dof), dtype=np.float32)

        for j in range(n_dof):
            interp[:, j] = np.interp(tgt_times, src_times, trajectory[:, j])

        return interp

    def _enforce_limits(
        self,
        trajectory: np.ndarray,
        current_joint_state: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """Enforce joint position and velocity limits."""
        # Standard safety clamp [-pi, pi] for generic joints
        trajectory = np.clip(trajectory, -3.14159, 3.14159)

        # Max velocity clipping
        if current_joint_state is not None and len(trajectory) > 0:
            max_delta = self.config.max_joint_velocity * (1.0 / self.config.sim_fps)
            n_dof = min(len(current_joint_state), trajectory.shape[1])
            first_step = trajectory[0, :n_dof]
            delta = np.clip(first_step - current_joint_state[:n_dof], -max_delta, max_delta)
            trajectory[0, :n_dof] = current_joint_state[:n_dof] + delta

        return trajectory

    def reset(self) -> None:
        """Reset internal filter states."""
        self._prev_action = None
