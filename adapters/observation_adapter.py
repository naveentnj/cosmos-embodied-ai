# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Standardized Observation Adapter for Multi-Modal Policy Inputs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import numpy as np


@dataclass
class Observation:
    """Universal multi-modal observation container."""
    rgb: Optional[np.ndarray] = None           # (H, W, 3) uint8
    depth: Optional[np.ndarray] = None         # (H, W) float32
    joint_position: Optional[np.ndarray] = None # (N,) float32
    joint_velocity: Optional[np.ndarray] = None # (N,) float32
    gripper_position: Optional[np.ndarray] = None # (1, 1) or (2, 1) float32
    end_effector_pose: Optional[np.ndarray] = None # (7,) pos + quat
    timestamp: float = 0.0
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_cosmos_payload(self, prompt: str = "Perform manipulation task") -> Dict[str, Any]:
        """Convert universal observation into Cosmos 3 Edge policy server format."""
        # Default fallback image if none provided (e.g. 540x640x3)
        if self.rgb is not None:
            img = np.asarray(self.rgb, dtype=np.uint8)
        else:
            img = np.full((540, 640, 3), 128, dtype=np.uint8)

        # Standard 28D joint observation for Cosmos
        if self.joint_position is not None:
            jpos = np.zeros(28, dtype=np.float32)
            n = min(len(self.joint_position), 28)
            jpos[:n] = self.joint_position[:n]
        else:
            jpos = np.zeros(28, dtype=np.float32)

        # Gripper state
        if self.gripper_position is not None:
            grip = np.asarray(self.gripper_position, dtype=np.float32)
            if grip.ndim == 1:
                grip = grip[np.newaxis, :]
        else:
            grip = np.array([[1.0]], dtype=np.float32)

        return {
            "prompt": prompt,
            "observation/image": img,
            "observation/joint_position": jpos,
            "observation/gripper_position": grip,
        }


class ObservationAdapter:
    """Processes and standardizes raw sensor outputs from Isaac Sim into Observation objects."""

    def __init__(self, target_image_size: tuple[int, int] = (540, 640)):
        self.target_image_size = target_image_size

    def adapt(
        self,
        raw_rgb: Optional[np.ndarray] = None,
        joint_state: Optional[np.ndarray] = None,
        gripper_state: Optional[np.ndarray] = None,
        timestamp: float = 0.0,
        extra: Optional[Dict[str, Any]] = None
    ) -> Observation:
        """Create structured Observation from raw inputs."""
        # Resize or format RGB if provided
        processed_rgb = None
        if raw_rgb is not None:
            processed_rgb = np.asarray(raw_rgb, dtype=np.uint8)
            if processed_rgb.ndim == 4:  # Batch dimension (1, H, W, 3)
                processed_rgb = processed_rgb[0]

        return Observation(
            rgb=processed_rgb,
            joint_position=np.asarray(joint_state, dtype=np.float32) if joint_state is not None else None,
            gripper_position=np.asarray(gripper_state, dtype=np.float32) if gripper_state is not None else None,
            timestamp=timestamp,
            extra=extra or {}
        )
