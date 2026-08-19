# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Structured JSON logger and benchmark report generator."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List
import numpy as np

from evaluation.metrics import EpisodeMetrics


class BenchmarkLogger:
    """Logs and persists episode evaluation results to JSON files."""

    def __init__(self, log_dir: str = "results"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)

    def log_episode(self, metrics: EpisodeMetrics) -> str:
        """Save episode results to disk."""
        target_dir = os.path.join(self.log_dir, metrics.robot_id, metrics.task_id)
        os.makedirs(target_dir, exist_ok=True)

        filename = f"episode_{metrics.episode_id:03d}.json"
        filepath = os.path.join(target_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(metrics.to_dict(), f, indent=2)

        return filepath

    def summarize_benchmark(self, all_episodes: List[EpisodeMetrics]) -> Dict[str, Any]:
        """Generate aggregated summary dictionary across all evaluated episodes."""
        if not all_episodes:
            return {}

        successes = [1.0 if e.success else 0.0 for e in all_episodes]
        latencies = [e.mean_inference_latency_ms for e in all_episodes]
        steps = [e.total_steps for e in all_episodes]

        return {
            "total_episodes": len(all_episodes),
            "success_rate": round(float(np.mean(successes)), 4),
            "mean_episode_steps": round(float(np.mean(steps)), 1),
            "mean_latency_ms": round(float(np.mean(latencies)), 2),
        }
