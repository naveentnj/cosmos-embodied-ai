# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Generic World Action Model (WAM) Policy Client."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional
import numpy as np

from policies.base_policy import BasePolicy, PolicyMetadata
from policies.cosmos.message_schema import CosmosMessageSchema
from policies.cosmos.websocket_client import WebSocketClient

logger = logging.getLogger(__name__)


class WAMPolicy(BasePolicy):
    """Generic World Action Model (WAM) Policy Implementation for Cosmos Edge and Nano."""

    def __init__(
        self, 
        host: str = "localhost", 
        port: int = 8000, 
        action_dim: int = 29, 
        model_name: str = "cosmos-edge",
        **kwargs
    ):
        super().__init__(host=host, port=port, **kwargs)
        self.action_dim = action_dim
        self.model_name = model_name
        self._client = WebSocketClient(host=self.host, port=self.port)
        
        # Determine specific metadata based on the model name
        open_loop_horizon = 16 if "nano" in self.model_name.lower() else 32
        
        self._metadata = PolicyMetadata(
            id=f"wam_{self.model_name.lower()}",
            name=f"World Action Model ({self.model_name})",
            action_dimension=self.action_dim,
            open_loop_horizon=open_loop_horizon,
            supports_language=True,
            supports_rgb=True,
            supports_depth=False,
        )

    @property
    def metadata(self) -> PolicyMetadata:
        return self._metadata

    def connect(self) -> bool:
        """Connect to remote WAM policy server."""
        self._is_connected = self._client.connect()
        return self._is_connected

    def reset(self) -> None:
        """Reset policy state."""
        pass

    def infer(self, observation: Dict[str, Any]) -> np.ndarray:
        """Send standardized observation to WAM server and return trajectory array."""
        prompt = observation.get("prompt", "Perform manipulation task")
        rgb = observation.get("observation/image", observation.get("rgb"))
        if rgb is None:
            rgb = np.full((540, 640, 3), 128, dtype=np.uint8)

        jpos = observation.get("observation/joint_position", observation.get("joint_position"))
        if jpos is None:
            jpos = np.zeros(28, dtype=np.float32)
        elif len(jpos) < 28:
            padded = np.zeros(28, dtype=np.float32)
            padded[:len(jpos)] = jpos
            jpos = padded
        elif len(jpos) > 28:
            jpos = jpos[:28]

        grip = observation.get("observation/gripper_position", observation.get("gripper_position"))
        if grip is None:
            grip = np.array([[1.0]], dtype=np.float32)
        elif grip.ndim == 1:
            grip = grip[np.newaxis, :]

        # WAM models reuse the Cosmos Message Schema for sending observations
        payload = CosmosMessageSchema.format_request(
            prompt=prompt,
            rgb_image=rgb,
            joint_positions=jpos,
            gripper_positions=grip,
        )

        response = self._client.send_and_receive(payload)
        
        # Action shape [Horizon, Action_Dim]
        horizon = self.metadata.open_loop_horizon
        raw_action = response.get("action", np.zeros((horizon, self.action_dim), dtype=np.float32))
        return np.asarray(raw_action, dtype=np.float32)

    def close(self) -> None:
        """Close policy connection."""
        self._client.close()
        self._is_connected = False
