# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Evaluation metrics for policy inference and task execution."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional
import numpy as np


@dataclass
class EpisodeMetrics:
    """Metrics collected during a single evaluation episode."""
    episode_id: int
    robot_id: str
    policy_id: str
    task_id: str
    success: bool = False
    total_steps: int = 0
    total_reward: float = 0.0
    inference_latencies_ms: List[float] = field(default_factory=list)
    action_norms: List[float] = field(default_factory=list)
    joint_limit_violations: int = 0

    @property
    def mean_inference_latency_ms(self) -> float:
        return float(np.mean(self.inference_latencies_ms)) if self.inference_latencies_ms else 0.0

    @property
    def mean_action_norm(self) -> float:
        return float(np.mean(self.action_norms)) if self.action_norms else 0.0

    def to_dict(self) -> dict:
        return {
            "episode_id": self.episode_id,
            "robot_id": self.robot_id,
            "policy_id": self.policy_id,
            "task_id": self.task_id,
            "success": self.success,
            "total_steps": self.total_steps,
            "total_reward": self.total_reward,
            "mean_inference_latency_ms": round(self.mean_inference_latency_ms, 2),
            "mean_action_norm": round(self.mean_action_norm, 4),
            "joint_limit_violations": self.joint_limit_violations,
        }
