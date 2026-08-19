# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for ActionAdapter pipeline."""

import numpy as np
import pytest
from adapters.action_adapter import ActionAdapter, ActionAdapterConfig


def test_action_adapter_interpolation():
    cfg = ActionAdapterConfig(robot_id="agibot_g1", policy_fps=15.0, sim_fps=50.0)
    adapter = ActionAdapter(cfg)

    # 32-step chunk from policy
    raw_chunk = np.ones((32, 29), dtype=np.float32)
    adapted = adapter.adapt(raw_chunk)

    # Expected length: ceil(32 * (50 / 15)) = ceil(106.66) = 107
    assert adapted.shape[0] == int(np.ceil(32 * (50.0 / 15.0)))
    assert adapted.shape[1] == 29
    assert not np.any(np.isnan(adapted))


def test_action_adapter_clamping():
    cfg = ActionAdapterConfig(robot_id="agibot_g1", enforce_limits=True)
    adapter = ActionAdapter(cfg)

    out_of_bounds = np.full((10, 29), 10.0, dtype=np.float32)
    adapted = adapter.adapt(out_of_bounds)
    assert np.all(adapted <= 3.14159)
    assert np.all(adapted >= -3.14159)
