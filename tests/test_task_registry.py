# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for TaskRegistry and Task implementations."""

import pytest
from tasks.task_registry import TaskRegistry
from tasks.base_task import BaseTask


def test_task_registry_discovery():
    ids = TaskRegistry.list_ids()
    assert "banana_in_bowl" in ids
    assert "pick_place" in ids
    assert "object_reaching" in ids


def test_task_instantiation():
    for tid in TaskRegistry.list_ids():
        task = TaskRegistry.create(tid)
        assert isinstance(task, BaseTask)
        assert task.id == tid
