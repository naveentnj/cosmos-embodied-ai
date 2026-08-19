# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Object Reaching & Stacking Task Implementation."""

from __future__ import annotations

import os
from typing import Any, Optional

from tasks.base_task import BaseTask, TaskMetadata


class ObjectReachingTask(BaseTask):
    """Task: Reach and manipulate multiple objects (Rubik's cubes / blocks)."""

    def __init__(self, stage: Any = None, asset_root: Optional[str] = None):
        meta = TaskMetadata(
            id="object_reaching",
            name="Object Reaching Task",
            description="Reach to the target object with the robot end-effector",
            scene_usd_rel_path="scenes/rubiks_cube_3.usda",
            default_prompt="Reach for the cube and grasp it",
            max_steps=500,
        )
        super().__init__(metadata=meta, stage=stage, asset_root=asset_root)

    def setup(self, stage: Any) -> None:
        self.stage = stage
        if stage is None:
            return
        try:
            from pxr import Gf, UsdGeom
            if self.asset_root:
                full_scene_path = os.path.join(self.asset_root, self.metadata.scene_usd_rel_path)
            else:
                full_scene_path = self.metadata.scene_usd_rel_path

            if os.path.isfile(full_scene_path):
                scene_prim = stage.DefinePrim("/World/Scene")
                scene_prim.GetReferences().AddReference(full_scene_path)
                xform = UsdGeom.Xformable(scene_prim)
                xform.ClearXformOpOrder()
                xform.AddTranslateOp().Set(Gf.Vec3d(0.55, 0.0, 0.0))
        except Exception:
            pass

    def reset(self) -> None:
        super().reset()

    def is_success(self) -> bool:
        return False
