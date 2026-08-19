# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Base policy abstraction for World Action Models and VLA models."""

from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Any, Dict, Optional
import numpy as np


@dataclass
class PolicyMetadata:
    """Metadata describing a policy backend."""
    id: str
    name: str
    action_dimension: int
    open_loop_horizon: int = 32
    supports_language: bool = True
    supports_rgb: bool = True
    supports_depth: bool = False


class BasePolicy(abc.ABC):
    """Abstract Base Class for all policy models and remote servers."""

    def __init__(self, host: str = "localhost", port: int = 8000, **kwargs):
        self.host = host
        self.port = port
        self.kwargs = kwargs
        self._is_connected: bool = False

    @property
    @abc.abstractmethod
    def metadata(self) -> PolicyMetadata:
        """Return policy metadata."""
        pass

    @abc.abstractmethod
    def connect(self) -> bool:
        """Establish connection to policy server or load local model weights."""
        pass

    @abc.abstractmethod
    def reset(self) -> None:
        """Reset policy internal state between episodes."""
        pass

    @abc.abstractmethod
    def infer(self, observation: Dict[str, Any]) -> np.ndarray:
        """Run policy inference.
        
        Args:
            observation: Standardized observation dictionary containing RGB image,
                         joint positions, gripper state, and prompt instruction.
        
        Returns:
            Action trajectory array of shape [Horizon, Action_Dim].
        """
        pass

    @abc.abstractmethod
    def close(self) -> None:
        """Close connection and free resources."""
        pass
