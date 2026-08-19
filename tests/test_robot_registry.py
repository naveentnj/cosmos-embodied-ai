# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for RobotRegistry."""

import pytest
from adapters.robot_registry import RobotRegistry


def test_robot_registry_discovery():
    ids = RobotRegistry.list_ids()
    expected = ["agibot_g1", "unitree_g1", "unitree_h1_2", "fourier_gr1", "franka_panda"]
    for rid in expected:
        assert rid in ids, f"Robot '{rid}' missing from registry"


def test_robot_registry_metadata():
    meta = RobotRegistry.list_metadata()
    assert len(meta) >= 5
    ids = [m["id"] for m in meta]
    assert "agibot_g1" in ids
    assert "franka_panda" in ids


def test_robot_registry_config():
    cfg = RobotRegistry.get_config("agibot_g1")
    assert cfg["robot"]["id"] == "agibot_g1"
    assert cfg["kinematics"]["active_dof"] == 29
