# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Base robot abstraction for heterogeneous robot platforms."""

from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import numpy as np


@dataclass
class JointState:
    """Represents the joint state of an articulated robot."""
    names: List[str]
    positions: np.ndarray
    velocities: Optional[np.ndarray] = None
    torques: Optional[np.ndarray] = None
    timestamp: float = 0.0


@dataclass
class EndEffectorState:
    """Represents the pose and grasp state of an end-effector."""
    name: str
    position: np.ndarray  # (3,)
    orientation: np.ndarray  # (4,) quaternion [w, x, y, z] or [x, y, z, w]
    gripper_state: float = 0.0  # 0.0 = closed, 1.0 = open
    linear_velocity: Optional[np.ndarray] = None
    angular_velocity: Optional[np.ndarray] = None


@dataclass
class RobotMetadata:
    """Static metadata and kinematic specifications for a robot."""
    id: str
    name: str
    manufacturer: str
    robot_type: str  # "humanoid", "dual_arm", "single_arm", "quadruped"
    total_joints: int
    active_dof: int
    action_space_dim: int
    control_frequency_hz: float = 50.0
    end_effectors: Dict[str, str] = field(default_factory=dict)
    joint_names: List[str] = field(default_factory=list)
    default_joint_positions: Dict[str, float] = field(default_factory=dict)
    support_status: str = "AVAILABLE"  # AVAILABLE, EXPERIMENTAL, PARTIAL, NOT_INSTALLED


class BaseRobot(abc.ABC):
    """Abstract Base Class for all robot platforms in Cosmos Robotics Lab.
    
    This interface decouples high-level simulation, tasks, and policy inference
    from specific robot hardware/USD/URDF implementations.
    """

    def __init__(self, config: Dict[str, Any], stage: Any = None):
        """Initialize robot with configuration dictionary and optional USD stage.
        
        Args:
            config: Standardized robot configuration dictionary.
            stage: Omniverse USD Stage instance (if running in Isaac Sim).
        """
        self.config = config
        self.stage = stage
        self._articulation: Any = None
        self._is_loaded: bool = False
        self._metadata = self._parse_metadata(config)

    @property
    def metadata(self) -> RobotMetadata:
        """Return robot metadata."""
        return self._metadata

    @property
    def name(self) -> str:
        """Return robot display name."""
        return self._metadata.name

    @property
    def id(self) -> str:
        """Return robot unique ID."""
        return self._metadata.id

    @property
    def total_joints(self) -> int:
        """Return total physical joints in the kinematic tree."""
        return self._metadata.total_joints

    @property
    def active_dof(self) -> int:
        """Return number of actively controlled degrees of freedom."""
        return self._metadata.active_dof

    @property
    def action_space_dim(self) -> int:
        """Return action space dimension."""
        return self._metadata.action_space_dim

    @property
    def articulation(self) -> Any:
        """Return Isaac Lab Articulation instance."""
        return self._articulation

    @abc.abstractmethod
    def build_articulation_cfg(self) -> Any:
        """Construct Isaac Lab ArticulationCfg for spawning the robot."""
        pass

    @abc.abstractmethod
    def load(self, stage: Any = None) -> Any:
        """Load and spawn the robot into the simulation stage."""
        pass

    @abc.abstractmethod
    def reset(self, initial_pose: Optional[Dict[str, float]] = None) -> None:
        """Reset robot joints to default or specified initial pose."""
        pass

    @abc.abstractmethod
    def get_joint_state(self) -> JointState:
        """Read current joint positions, velocities, and names from simulation."""
        pass

    @abc.abstractmethod
    def get_end_effector_state(self, name: str = "primary") -> EndEffectorState:
        """Get end-effector pose and grasp state."""
        pass

    @abc.abstractmethod
    def apply_action(self, action: np.ndarray) -> None:
        """Apply physical action vector to robot actuators.
        
        Args:
            action: Array of joint targets sized to the robot's physical joints or active DoF.
        """
        pass

    @abc.abstractmethod
    def get_observation(self) -> Dict[str, Any]:
        """Extract standard observation dictionary from the robot state."""
        pass

    def _parse_metadata(self, config: Dict[str, Any]) -> RobotMetadata:
        """Parse configuration dictionary into structured metadata."""
        robot_sec = config.get("robot", {})
        kin_sec = config.get("kinematics", {})
        act_sec = config.get("action_space", {})
        ctrl_sec = config.get("control", {})
        
        return RobotMetadata(
            id=robot_sec.get("id", "unknown_robot"),
            name=robot_sec.get("name", "Unknown Robot"),
            manufacturer=robot_sec.get("manufacturer", "Generic"),
            robot_type=robot_sec.get("type", "humanoid"),
            total_joints=kin_sec.get("total_joints", 0),
            active_dof=kin_sec.get("active_dof", 0),
            action_space_dim=act_sec.get("dimensions", 0),
            control_frequency_hz=ctrl_sec.get("frequency_hz", 50.0),
            end_effectors=config.get("end_effectors", {}),
            joint_names=kin_sec.get("joint_names", []),
            default_joint_positions=config.get("default_joint_positions", {}),
            support_status=robot_sec.get("status", "AVAILABLE")
        )
