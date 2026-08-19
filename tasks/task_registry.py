# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Task Registry: Dynamic registration and factory for manipulation benchmark tasks."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Type

from tasks.base_task import BaseTask
from tasks.banana_in_bowl import BananaInBowlTask
from tasks.pick_place import PickPlaceTask
from tasks.object_reaching import ObjectReachingTask


class TaskRegistry:
    """Central registry for discovering and creating benchmark tasks."""

    _registry: Dict[str, Type[BaseTask]] = {
        "banana_in_bowl": BananaInBowlTask,
        "BananaInBowlTask": BananaInBowlTask,
        "pick_place": PickPlaceTask,
        "PickPlaceCylinderTask": PickPlaceTask,
        "object_reaching": ObjectReachingTask,
        "Stack3RubiksCubeTask": ObjectReachingTask,
        "StackYellowOnRedTask": PickPlaceTask,
    }

    @classmethod
    def register(cls, task_id: str, task_cls: Type[BaseTask]) -> None:
        cls._registry[task_id] = task_cls

    @classmethod
    def get(cls, task_id: str) -> Type[BaseTask]:
        if task_id not in cls._registry:
            raise KeyError(
                f"Task '{task_id}' not found. Available: {cls.list_ids()}"
            )
        return cls._registry[task_id]

    @classmethod
    def create(cls, task_id: str, stage: Any = None, asset_root: Optional[str] = None) -> BaseTask:
        task_cls = cls.get(task_id)
        return task_cls(stage=stage, asset_root=asset_root)

    @classmethod
    def list_ids(cls) -> List[str]:
        # Return canonical unique IDs
        return ["banana_in_bowl", "pick_place", "object_reaching"]
