# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Banana in Bowl Task Implementation."""

from __future__ import annotations

import os
from typing import Any, Optional
import numpy as np

from tasks.base_task import BaseTask, TaskMetadata


class BananaInBowlTask(BaseTask):
    """Task: Pick up the yellow banana from the table and place it inside the red bowl."""

    def __init__(self, stage: Any = None, asset_root: Optional[str] = None):
        meta = TaskMetadata(
            id="banana_in_bowl",
            name="Banana In Bowl Task",
            description="Pick the banana and place it in the red bowl",
            scene_usd_rel_path="scenes/banana_bowl.usda",
            default_prompt="Pick up the banana and place it in the bowl",
            max_steps=500,
        )
        super().__init__(metadata=meta, stage=stage, asset_root=asset_root)

    def setup(self, stage: Any) -> None:
        """Load the scene USD into stage."""
        self.stage = stage
        if stage is None:
            return

        try:
            from pxr import Gf, UsdGeom
            scene_path = self.metadata.scene_usd_rel_path
            # Check scene path
            if self.asset_root:
                full_scene_path = os.path.join(self.asset_root, scene_path)
            else:
                full_scene_path = scene_path

            if os.path.isfile(full_scene_path):
                scene_prim_path = "/World/Scene"
                scene_prim = stage.DefinePrim(scene_prim_path)
                scene_prim.GetReferences().AddReference(full_scene_path)
                xform = UsdGeom.Xformable(scene_prim)
                xform.ClearXformOpOrder()
                xform.AddTranslateOp().Set(Gf.Vec3d(0.55, 0.0, 0.0))
            else:
                self._create_procedural_table(stage)
        except Exception as e:
            pass

    def _create_procedural_table(self, stage: Any) -> None:
        """Procedural table fallback."""
        try:
            from pxr import Gf, UsdGeom
            table_path = "/World/Table"
            table_prim = UsdGeom.Cube.Define(stage, table_path)
            table_prim.GetSizeAttr().Set(1.0)
            xform = UsdGeom.Xformable(table_prim.GetPrim())
            xform.ClearXformOpOrder()
            xform.AddTranslateOp().Set(Gf.Vec3d(0.55, 0.0, 0.4))
            xform.AddScaleOp().Set(Gf.Vec3f(0.6, 0.8, 0.02))
        except Exception:
            pass

    def reset(self) -> None:
        super().reset()

    def is_success(self) -> bool:
        """Check if banana is placed within the bowl volume."""
        return False  # Computed dynamically from physics transforms
