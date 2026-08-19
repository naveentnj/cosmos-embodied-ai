# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Base simulation environment abstraction."""

from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple
import numpy as np

from adapters.observation_adapter import Observation


@dataclass
class StepResult:
    """Standard return object from an environment step."""
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, Any]


class BaseEnvironment(abc.ABC):
    """Abstract simulation environment interface."""

    def __init__(self, dt: float = 1.0 / 50.0, headless: bool = False):
        self.dt = dt
        self.headless = headless
        self._is_running: bool = False

    @abc.abstractmethod
    def launch(self) -> None:
        """Launch simulator and initialize rendering context."""
        pass

    @abc.abstractmethod
    def reset(self) -> Observation:
        """Reset environment, robot, and scene objects to initial state."""
        pass

    @abc.abstractmethod
    def step(self, action: np.ndarray) -> StepResult:
        """Apply action, step physics by dt, and return StepResult."""
        pass

    @abc.abstractmethod
    def get_observation(self) -> Observation:
        """Capture sensor observations."""
        pass

    @abc.abstractmethod
    def close(self) -> None:
        """Shut down simulation app."""
        pass
