# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Generalized Action Space Definitions and Transformations."""

from __future__ import annotations

import enum
from dataclasses import dataclass
from typing import List, Optional, Tuple
import numpy as np


class ActionType(enum.Enum):
    """Supported action space types."""
    JOINT_POSITION = "joint_position"
    JOINT_VELOCITY = "joint_velocity"
    JOINT_TORQUE = "joint_torque"
    END_EFFECTOR_DELTA = "end_effector_delta"
    END_EFFECTOR_POSE = "end_effector_pose"


class MappingType(enum.Enum):
    """Transformation mapping types between source and target spaces."""
    IDENTITY = "identity"         # 29D -> 29D (1:1 bijective)
    PROJECTION = "projection"     # 29D -> 27D / 28D (higher to lower, drops unused DoFs)
    EXPANSION = "expansion"       # 27D -> 29D (lower to higher, zero-pads)
    SUBSET = "subset"             # 29D -> selected joints (e.g. arm-only)
    PANDA_8D = "panda_8d"         # 29D -> 8D (7 arm + 1 gripper)


@dataclass(frozen=True)
class ActionSpace:
    """Specification of an action space."""
    dimensions: int
    action_type: ActionType = ActionType.JOINT_POSITION
    low: Optional[np.ndarray] = None
    high: Optional[np.ndarray] = None
    joint_names: Optional[List[str]] = None

    def clamp(self, action: np.ndarray) -> np.ndarray:
        """Clamp action within upper and lower bounds."""
        if self.low is not None and self.high is not None:
            return np.clip(action, self.low, self.high)
        return action

    def validate(self, action: np.ndarray) -> bool:
        """Check if action matches dimension and is finite."""
        if not isinstance(action, np.ndarray):
            return False
        if action.shape[-1] != self.dimensions:
            return False
        if not np.all(np.isfinite(action)):
            return False
        return True


# Predefined standard action spaces
COSMOS_AGIBOT_29D = ActionSpace(dimensions=29, action_type=ActionType.JOINT_POSITION)
UNITREE_G1_29D = ActionSpace(dimensions=29, action_type=ActionType.JOINT_POSITION)
UNITREE_H1_27D = ActionSpace(dimensions=27, action_type=ActionType.JOINT_POSITION)
FOURIER_GR1_28D = ActionSpace(dimensions=28, action_type=ActionType.JOINT_POSITION)
DROID_PANDA_8D = ActionSpace(dimensions=8, action_type=ActionType.JOINT_POSITION)
