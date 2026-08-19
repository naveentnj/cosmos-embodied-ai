# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Generic Vision-Language-Action (VLA) Policy Interface."""

from __future__ import annotations

from typing import Any, Dict
import numpy as np

from policies.base_policy import BasePolicy, PolicyMetadata


class VLAPolicy(BasePolicy):
    """NVIDIA Cosmos Reason Vision-Language-Action (Cosmos-Reason2-2B VLA) Policy Interface."""

    def __init__(self, host: str = "localhost", port: int = 8001, action_dim: int = 29, **kwargs):
        super().__init__(host=host, port=port, **kwargs)
        self.action_dim = action_dim
        self._metadata = PolicyMetadata(
            id="vla",
            name="NVIDIA Cosmos Reason (Cosmos-Reason2-2B VLA)",
            action_dimension=self.action_dim,
            open_loop_horizon=16,
            supports_language=True,
            supports_rgb=True,
            supports_depth=True,
        )

    @property
    def metadata(self) -> PolicyMetadata:
        return self._metadata

    def connect(self) -> bool:
        self._is_connected = True
        return True

    def reset(self) -> None:
        pass

    def infer(self, observation: Dict[str, Any]) -> np.ndarray:
        """Infer actions from VLA model."""
        horizon = self.metadata.open_loop_horizon
        return np.zeros((horizon, self.action_dim), dtype=np.float32)

    def close(self) -> None:
        self._is_connected = False
