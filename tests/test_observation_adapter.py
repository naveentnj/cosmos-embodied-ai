# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for ObservationAdapter and Observation container."""

import numpy as np
import pytest
from adapters.observation_adapter import Observation, ObservationAdapter


def test_observation_cosmos_payload():
    rgb = np.zeros((540, 640, 3), dtype=np.uint8)
    jpos = np.ones(34, dtype=np.float32)
    obs = Observation(rgb=rgb, joint_position=jpos, gripper_position=np.array([[1.0]]))

    payload = obs.to_cosmos_payload(prompt="Test Prompt")
    assert payload["prompt"] == "Test Prompt"
    assert payload["observation/image"].shape == (540, 640, 3)
    assert payload["observation/joint_position"].shape == (28,)
    assert payload["observation/gripper_position"].shape == (1, 1)


def test_observation_adapter():
    adapter = ObservationAdapter()
    raw_rgb = np.ones((540, 640, 3), dtype=np.uint8)
    raw_jpos = np.zeros(29, dtype=np.float32)
    obs = adapter.adapt(raw_rgb=raw_rgb, joint_state=raw_jpos)

    assert obs.rgb is not None
    assert obs.joint_position is not None
    assert len(obs.joint_position) == 29
