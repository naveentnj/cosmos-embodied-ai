# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for ActionSpace and MappingType."""

import numpy as np
import pytest
from adapters.action_space import (
    ActionSpace,
    ActionType,
    MappingType,
    COSMOS_AGIBOT_29D,
    UNITREE_G1_29D,
    UNITREE_H1_27D,
    FOURIER_GR1_28D,
    DROID_PANDA_8D,
)


def test_action_space_dimensions():
    assert COSMOS_AGIBOT_29D.dimensions == 29
    assert UNITREE_G1_29D.dimensions == 29
    assert UNITREE_H1_27D.dimensions == 27
    assert FOURIER_GR1_28D.dimensions == 28
    assert DROID_PANDA_8D.dimensions == 8


def test_action_space_validation():
    space = COSMOS_AGIBOT_29D
    valid_act = np.zeros(29, dtype=np.float32)
    assert space.validate(valid_act) is True

    # Wrong dimension
    wrong_dim = np.zeros(20, dtype=np.float32)
    assert space.validate(wrong_dim) is False

    # NaN handling
    nan_act = np.zeros(29, dtype=np.float32)
    nan_act[5] = np.nan
    assert space.validate(nan_act) is False


def test_action_space_clamping():
    low = np.full(5, -1.0, dtype=np.float32)
    high = np.full(5, 1.0, dtype=np.float32)
    space = ActionSpace(dimensions=5, low=low, high=high)

    test_act = np.array([-2.5, 0.5, 3.0, -1.0, 1.0], dtype=np.float32)
    clamped = space.clamp(test_act)
    assert np.all(clamped >= -1.0)
    assert np.all(clamped <= 1.0)
    assert clamped[0] == -1.0
    assert clamped[2] == 1.0
