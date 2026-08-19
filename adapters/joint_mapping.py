# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Declarative Joint Mapping Framework across Heterogeneous Robots."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np

from adapters.action_space import ActionSpace, MappingType, COSMOS_AGIBOT_29D, UNITREE_G1_29D, UNITREE_H1_27D, FOURIER_GR1_28D, DROID_PANDA_8D


@dataclass
class JointMapping:
    """Bijective or projective mapping between Cosmos WAM action space and robot joint space."""

    source_space: ActionSpace
    target_space: ActionSpace
    mapping_type: MappingType
    source_to_target_indices: np.ndarray  # Shape: (source_dim,) -> index in target (-1 if unmapped)
    target_to_source_indices: np.ndarray  # Shape: (target_dim,) -> index in source (-1 if unmapped)
    sign_corrections: np.ndarray          # Multipliers (+1.0 or -1.0)
    offset_corrections: np.ndarray        # Additive radian offsets
    active_dims: int                      # Number of active source dimensions

    def forward(self, source_action: np.ndarray) -> np.ndarray:
        """Convert source action vector (e.g. Cosmos 29D) to target robot action vector."""
        source_action = np.asarray(source_action, dtype=np.float32)
        batch_shape = source_action.shape[:-1]
        target_dim = self.target_space.dimensions
        target_action = np.zeros((*batch_shape, target_dim), dtype=np.float32)

        # Apply sign and offset
        n_act = min(self.active_dims, source_action.shape[-1])
        corrected = source_action[..., :n_act] * self.sign_corrections[:n_act] + self.offset_corrections[:n_act]

        for s_idx in range(n_act):
            t_idx = self.source_to_target_indices[s_idx]
            if 0 <= t_idx < target_dim:
                target_action[..., t_idx] = corrected[..., s_idx]

        return target_action

    def inverse(self, target_action: np.ndarray) -> np.ndarray:
        """Convert target action back to source action (identity/reconstruction for bijective mappings)."""
        target_action = np.asarray(target_action, dtype=np.float32)
        batch_shape = target_action.shape[:-1]
        source_dim = self.source_space.dimensions
        source_action = np.zeros((*batch_shape, source_dim), dtype=np.float32)

        n_tgt = min(target_action.shape[-1], len(self.target_to_source_indices))
        for t_idx in range(n_tgt):
            s_idx = self.target_to_source_indices[t_idx]
            if 0 <= s_idx < source_dim:
                source_action[..., s_idx] = target_action[..., t_idx]

        # Invert offset and sign
        n_act = min(self.active_dims, source_dim)
        source_action[..., :n_act] -= self.offset_corrections[:n_act]
        signs = np.where(self.sign_corrections[:n_act] != 0, self.sign_corrections[:n_act], 1.0)
        source_action[..., :n_act] /= signs

        return source_action

    def validate(self, action: np.ndarray) -> bool:
        """Validate input action array."""
        return self.source_space.validate(action)

    def roundtrip(self, test_actions: Optional[np.ndarray] = None, rtol: float = 1e-4) -> bool:
        """Verify roundtrip consistency for bijective mappings."""
        if self.mapping_type != MappingType.IDENTITY:
            return True  # Non-bijective projections are not expected to be full roundtrip

        if test_actions is None:
            rng = np.random.default_rng(42)
            test_actions = rng.uniform(-1.0, 1.0, size=(50, self.source_space.dimensions)).astype(np.float32)

        for act in test_actions:
            fwd = self.forward(act)
            inv = self.inverse(fwd)
            if not np.allclose(act[:self.active_dims], inv[:self.active_dims], rtol=rtol):
                return False
        return True


def build_agibot_g1_mapping() -> JointMapping:
    """Build 1:1 Identity mapping for AgiBot G1 Omnipicker (29D)."""
    s_to_t = np.arange(29, dtype=np.int32)
    t_to_s = np.arange(29, dtype=np.int32)
    return JointMapping(
        source_space=COSMOS_AGIBOT_29D,
        target_space=COSMOS_AGIBOT_29D,
        mapping_type=MappingType.IDENTITY,
        source_to_target_indices=s_to_t,
        target_to_source_indices=t_to_s,
        sign_corrections=np.ones(29, dtype=np.float32),
        offset_corrections=np.zeros(29, dtype=np.float32),
        active_dims=20,
    )


def build_unitree_g1_mapping() -> JointMapping:
    """Build mapping from Cosmos 29D to Unitree G1 29-DoF layout."""
    # Cosmos [0:7] left arm -> G1 [4:11]
    # Cosmos [7:14] right arm -> G1 [11:18]
    # Cosmos [14:16] grippers -> G1 [18:20]
    # Cosmos [16:18] head yaw/pitch -> G1 [2:4]
    # Cosmos [18:20] waist pitch/lift -> G1 [1, 0]
    s_to_t = np.array([
        4, 5, 6, 7, 8, 9, 10,       # left arm
        11, 12, 13, 14, 15, 16, 17, # right arm
        18, 19,                     # grippers
        2, 3,                       # head
        1, 0,                       # waist
        -1, -1, -1, -1, -1, -1, -1, -1, -1  # padding
    ], dtype=np.int32)

    t_to_s = np.full(29, -1, dtype=np.int32)
    for s_idx, t_idx in enumerate(s_to_t):
        if 0 <= t_idx < 29:
            t_to_s[t_idx] = s_idx

    return JointMapping(
        source_space=COSMOS_AGIBOT_29D,
        target_space=UNITREE_G1_29D,
        mapping_type=MappingType.IDENTITY,
        source_to_target_indices=s_to_t,
        target_to_source_indices=t_to_s,
        sign_corrections=np.ones(29, dtype=np.float32),
        offset_corrections=np.zeros(29, dtype=np.float32),
        active_dims=20,
    )


def build_unitree_h1_2_mapping() -> JointMapping:
    """Build projection mapping from Cosmos 29D to Unitree H1-2 27-DoF."""
    # Cosmos [0:7] left arm -> H1 [3:10]
    # Cosmos [7:14] right arm -> H1 [10:17]
    # Cosmos [14:16] grippers -> H1 [17, 22]
    # Cosmos [16:18] head -> H1 [1, 2]
    # Cosmos [18] waist pitch -> H1 [0] (waist yaw)
    # Cosmos [19] waist lift -> unmapped (-1)
    s_to_t = np.array([
        3, 4, 5, 6, 7, 8, 9,
        10, 11, 12, 13, 14, 15, 16,
        17, 22,
        1, 2,
        0, -1,
        -1, -1, -1, -1, -1, -1, -1, -1, -1
    ], dtype=np.int32)

    t_to_s = np.full(27, -1, dtype=np.int32)
    for s_idx, t_idx in enumerate(s_to_t):
        if 0 <= t_idx < 27:
            t_to_s[t_idx] = s_idx

    return JointMapping(
        source_space=COSMOS_AGIBOT_29D,
        target_space=UNITREE_H1_27D,
        mapping_type=MappingType.PROJECTION,
        source_to_target_indices=s_to_t,
        target_to_source_indices=t_to_s,
        sign_corrections=np.ones(29, dtype=np.float32),
        offset_corrections=np.zeros(29, dtype=np.float32),
        active_dims=19,
    )


def build_fourier_gr1_mapping() -> JointMapping:
    """Build projection mapping from Cosmos 29D to Fourier GR-1 28-DoF."""
    # Cosmos [0:7] left arm -> GR1 [6:13]
    # Cosmos [7:14] right arm -> GR1 [13:20]
    # Cosmos [14:16] grippers -> GR1 [12, 19]
    # Cosmos [16:18] head -> GR1 [3, 4]
    # Cosmos [18:20] waist -> GR1 [0, 1]
    s_to_t = np.array([
        6, 7, 8, 9, 10, 11, 12,
        13, 14, 15, 16, 17, 18, 19,
        -1, -1,
        3, 4,
        0, 1,
        -1, -1, -1, -1, -1, -1, -1, -1, -1
    ], dtype=np.int32)

    t_to_s = np.full(28, -1, dtype=np.int32)
    for s_idx, t_idx in enumerate(s_to_t):
        if 0 <= t_idx < 28:
            t_to_s[t_idx] = s_idx

    return JointMapping(
        source_space=COSMOS_AGIBOT_29D,
        target_space=FOURIER_GR1_28D,
        mapping_type=MappingType.PROJECTION,
        source_to_target_indices=s_to_t,
        target_to_source_indices=t_to_s,
        sign_corrections=np.ones(29, dtype=np.float32),
        offset_corrections=np.zeros(29, dtype=np.float32),
        active_dims=18,
    )


def build_franka_panda_mapping() -> JointMapping:
    """Build mapping from Cosmos 29D / 8D to Franka Emika Panda (8-DoF)."""
    # Uses right arm (indices 7:14) -> Panda arm [0:7], gripper [15] -> Panda gripper [7]
    s_to_t = np.array([
        -1, -1, -1, -1, -1, -1, -1,  # left arm ignored
        0, 1, 2, 3, 4, 5, 6,         # right arm -> panda joints 1..7
        -1, 7,                       # right gripper -> panda gripper
        -1, -1, -1, -1,
        -1, -1, -1, -1, -1, -1, -1, -1, -1
    ], dtype=np.int32)

    t_to_s = np.full(8, -1, dtype=np.int32)
    for s_idx, t_idx in enumerate(s_to_t):
        if 0 <= t_idx < 8:
            t_to_s[t_idx] = s_idx

    return JointMapping(
        source_space=COSMOS_AGIBOT_29D,
        target_space=DROID_PANDA_8D,
        mapping_type=MappingType.PANDA_8D,
        source_to_target_indices=s_to_t,
        target_to_source_indices=t_to_s,
        sign_corrections=np.ones(29, dtype=np.float32),
        offset_corrections=np.zeros(29, dtype=np.float32),
        active_dims=16,
    )


def get_joint_mapping_for_robot(robot_id: str) -> JointMapping:
    """Factory function to get joint mapping for any supported robot ID."""
    mappings = {
        "agibot_g1": build_agibot_g1_mapping,
        "unitree_g1": build_unitree_g1_mapping,
        "unitree_h1_2": build_unitree_h1_2_mapping,
        "fourier_gr1": build_fourier_gr1_mapping,
        "franka_panda": build_franka_panda_mapping,
    }
    factory = mappings.get(robot_id)
    if factory is None:
        raise ValueError(f"Unknown robot ID: '{robot_id}'. Supported: {list(mappings.keys())}")
    return factory()
