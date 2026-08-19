# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Adapters for action spaces, joint mappings, observations, and robot registry."""

from adapters.action_space import (
    ActionSpace,
    ActionType,
    MappingType,
    COSMOS_AGIBOT_29D,
    UNITREE_G1_29D,
    UNITREE_H1_27D,
    FOURIER_GR1_28D,
    DROID_PANDA_8D,
)
from adapters.joint_mapping import (
    JointMapping,
    get_joint_mapping_for_robot,
    build_agibot_g1_mapping,
    build_unitree_g1_mapping,
    build_unitree_h1_2_mapping,
    build_fourier_gr1_mapping,
    build_franka_panda_mapping,
)
from adapters.action_adapter import ActionAdapter, ActionAdapterConfig
from adapters.observation_adapter import Observation, ObservationAdapter
from adapters.robot_registry import RobotRegistry

__all__ = [
    "ActionSpace",
    "ActionType",
    "MappingType",
    "COSMOS_AGIBOT_29D",
    "UNITREE_G1_29D",
    "UNITREE_H1_27D",
    "FOURIER_GR1_28D",
    "DROID_PANDA_8D",
    "JointMapping",
    "get_joint_mapping_for_robot",
    "build_agibot_g1_mapping",
    "build_unitree_g1_mapping",
    "build_unitree_h1_2_mapping",
    "build_fourier_gr1_mapping",
    "build_franka_panda_mapping",
    "ActionAdapter",
    "ActionAdapterConfig",
    "Observation",
    "ObservationAdapter",
    "RobotRegistry",
]
