# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for JointMapping and transformations across robots."""

import numpy as np
import pytest
from adapters.joint_mapping import (
    JointMapping,
    build_agibot_g1_mapping,
    build_unitree_g1_mapping,
    build_unitree_h1_2_mapping,
    build_fourier_gr1_mapping,
    build_franka_panda_mapping,
    get_joint_mapping_for_robot,
)


def test_agibot_g1_roundtrip():
    mapping = build_agibot_g1_mapping()
    assert mapping.roundtrip() is True


def test_unitree_g1_roundtrip():
    mapping = build_unitree_g1_mapping()
    assert mapping.roundtrip() is True


def test_unitree_h1_2_projection():
    mapping = build_unitree_h1_2_mapping()
    act29 = np.ones(29, dtype=np.float32)
    act27 = mapping.forward(act29)
    assert act27.shape == (27,)
    assert not np.any(np.isnan(act27))


def test_fourier_gr1_projection():
    mapping = build_fourier_gr1_mapping()
    act29 = np.ones(29, dtype=np.float32)
    act28 = mapping.forward(act29)
    assert act28.shape == (28,)
    assert not np.any(np.isnan(act28))


def test_franka_panda_mapping():
    mapping = build_franka_panda_mapping()
    act29 = np.arange(29, dtype=np.float32)
    act8 = mapping.forward(act29)
    assert act8.shape == (8,)
    # Right arm joints are mapped
    assert act8[0] == act29[7]
    assert act8[6] == act29[13]


def test_factory():
    for rid in ["agibot_g1", "unitree_g1", "unitree_h1_2", "fourier_gr1", "franka_panda"]:
        m = get_joint_mapping_for_robot(rid)
        assert isinstance(m, JointMapping)
