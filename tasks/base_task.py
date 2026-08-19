# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Base task abstraction for robotics manipulation benchmarks."""

from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Any, Dict, Optional
import numpy as np


@dataclass
class TaskMetadata:
    """Metadata describing a manipulation task."""
    id: str
    name: str
    description: str
    scene_usd_rel_path: str
    default_prompt: str
    max_steps: int = 500


class BaseTask(abc.ABC):
    """Abstract Base Class for all simulation manipulation tasks."""

    def __init__(self, metadata: TaskMetadata, stage: Any = None, asset_root: Optional[str] = None):
        self.metadata = metadata
        self.stage = stage
        self.asset_root = asset_root
        self.step_count: int = 0

    @property
    def name(self) -> str:
        return self.metadata.name

    @property
    def id(self) -> str:
        return self.metadata.id

    @property
    def default_prompt(self) -> str:
        return self.metadata.default_prompt

    @abc.abstractmethod
    def setup(self, stage: Any) -> None:
        """Load USD scene, table, lighting, and target objects into stage."""
        pass

    @abc.abstractmethod
    def reset(self) -> None:
        """Reset object poses and task step counters."""
        self.step_count = 0

    @abc.abstractmethod
    def is_success(self) -> bool:
        """Evaluate if task success condition is satisfied."""
        pass

    def is_done(self) -> bool:
        """Check if episode has ended."""
        return self.step_count >= self.metadata.max_steps or self.is_success()

    def compute_reward(self) -> float:
        """Compute task reward."""
        return 1.0 if self.is_success() else 0.0
