# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Benchmark Evaluator: Orchestrates policy rollouts and metric collection."""

from __future__ import annotations

import time
from typing import List, Optional
import numpy as np

from adapters.action_adapter import ActionAdapter
from environments.base_environment import BaseEnvironment
from evaluation.metrics import EpisodeMetrics
from evaluation.logging import BenchmarkLogger
from policies.base_policy import BasePolicy


class Evaluator:
    """Runs evaluation episodes across environment and policy."""

    def __init__(
        self,
        env: BaseEnvironment,
        policy: BasePolicy,
        action_adapter: ActionAdapter,
        logger: Optional[BenchmarkLogger] = None,
    ):
        self.env = env
        self.policy = policy
        self.action_adapter = action_adapter
        self.logger = logger or BenchmarkLogger()

    def run_episode(self, episode_id: int, max_steps: int = 500) -> EpisodeMetrics:
        """Run a single evaluation episode."""
        metrics = EpisodeMetrics(
            episode_id=episode_id,
            robot_id=self.action_adapter.config.robot_id,
            policy_id=self.policy.metadata.id,
            task_id=getattr(self.env, "task", type("", (), {"id": "task"})).id,
        )

        obs = self.env.reset()
        self.policy.reset()
        self.action_adapter.reset()

        step = 0
        action_queue: List[np.ndarray] = []

        while step < max_steps:
            if len(action_queue) == 0:
                t0 = time.perf_counter()
                payload = obs.to_cosmos_payload(prompt="Execute manipulation task")
                raw_actions = self.policy.infer(payload)
                latency_ms = (time.perf_counter() - t0) * 1000.0
                metrics.inference_latencies_ms.append(latency_ms)

                # Adapt trajectory
                curr_jpos = obs.joint_position
                adapted_traj = self.action_adapter.adapt(raw_actions, current_joint_state=curr_jpos)
                action_queue.extend(list(adapted_traj))

            if len(action_queue) > 0:
                act = action_queue.pop(0)
            else:
                act = np.zeros(self.action_adapter.joint_mapping.target_space.dimensions, dtype=np.float32)

            metrics.action_norms.append(float(np.linalg.norm(act)))
            step_result = self.env.step(act)
            obs = step_result.observation
            metrics.total_reward += step_result.reward
            step += 1

            if step_result.done:
                metrics.success = step_result.info.get("success", False)
                break

        metrics.total_steps = step
        self.logger.log_episode(metrics)
        return metrics
