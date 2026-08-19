# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Message schema definitions for Cosmos World Action Model policy server."""

from __future__ import annotations

from typing import Any, Dict
import numpy as np


class CosmosMessageSchema:
    """Validator and formatter for Cosmos 3 Edge policy server communication."""

    @staticmethod
    def validate_request(payload: Dict[str, Any]) -> bool:
        """Validate request payload against Cosmos server requirements."""
        required_keys = ["prompt", "observation/image", "observation/joint_position", "observation/gripper_position"]
        for k in required_keys:
            if k not in payload:
                return False
        return True

    @staticmethod
    def format_request(
        prompt: str,
        rgb_image: np.ndarray,
        joint_positions: np.ndarray,
        gripper_positions: np.ndarray,
    ) -> Dict[str, Any]:
        """Format request payload."""
        return {
            "prompt": str(prompt),
            "observation/image": np.asarray(rgb_image, dtype=np.uint8),
            "observation/joint_position": np.asarray(joint_positions, dtype=np.float32),
            "observation/gripper_position": np.asarray(gripper_positions, dtype=np.float32),
        }
