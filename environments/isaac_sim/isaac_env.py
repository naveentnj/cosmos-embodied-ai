# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""NVIDIA Isaac Sim / Isaac Lab Simulation Environment Implementation."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional
import numpy as np

from environments.base_environment import BaseEnvironment, StepResult
from adapters.observation_adapter import Observation, ObservationAdapter
from robots.base_robot import BaseRobot
from tasks.base_task import BaseTask

logger = logging.getLogger(__name__)


class IsaacSimEnvironment(BaseEnvironment):
    """Encapsulates Isaac Sim 5.1 / Isaac Lab physics, lights, cameras, and stage."""

    def __init__(
        self,
        robot: BaseRobot,
        task: BaseTask,
        dt: float = 1.0 / 50.0,
        headless: bool = False,
        render_camera: bool = True,
    ):
        super().__init__(dt=dt, headless=headless)
        self.robot = robot
        self.task = task
        self.render_camera = render_camera
        self.sim: Any = None
        self.stage: Any = None
        self.obs_adapter = ObservationAdapter()
        self._sim_app: Any = None

    def setup_scene(self) -> None:
        """Create ground plane and lighting."""
        try:
            import omni.usd
            from pxr import Gf, UsdGeom, UsdLux
            import isaaclab.sim as sim_utils

            self.stage = omni.usd.get_context().get_stage()

            # 1. Ground plane
            ground_prim_path = "/World/GroundPlane"
            if not self.stage.GetPrimAtPath(ground_prim_path).IsValid():
                sim_utils.GroundPlaneCfg(
                    physics_material=sim_utils.RigidBodyMaterialCfg(
                        static_friction=1.0, dynamic_friction=1.0, restitution=0.0
                    ),
                ).func(ground_prim_path, sim_utils.GroundPlaneCfg())

            # 2. Dome light
            dome_light_path = "/World/DomeLight"
            if not self.stage.GetPrimAtPath(dome_light_path).IsValid():
                dome_light = UsdLux.DomeLight.Define(self.stage, dome_light_path)
                dome_light.GetIntensityAttr().Set(1500.0)

            # 3. Distant light
            dist_light_path = "/World/DistantLight"
            if not self.stage.GetPrimAtPath(dist_light_path).IsValid():
                dist_light = UsdLux.DistantLight.Define(self.stage, dist_light_path)
                dist_light.GetIntensityAttr().Set(3000.0)
                xform = UsdGeom.Xformable(dist_light.GetPrim())
                xform.ClearXformOpOrder()
                xform.AddRotateXYZOp().Set(Gf.Vec3f(-45.0, 30.0, 0.0))

            # 4. Camera view
            cam_path = "/World/PerspectiveCam"
            if not self.stage.GetPrimAtPath(cam_path).IsValid():
                cam = UsdGeom.Camera.Define(self.stage, cam_path)
                cam.GetFocalLengthAttr().Set(24.0)
                xform_c = UsdGeom.Xformable(cam.GetPrim())
                xform_c.ClearXformOpOrder()
                xform_c.AddTranslateOp().Set(Gf.Vec3d(1.8, 1.2, 1.6))
                xform_c.AddRotateXYZOp().Set(Gf.Vec3f(-30.0, 0.0, 35.0))

        except Exception as e:
            logger.warning(f"Error during scene setup: {e}")

    def launch(self) -> None:
        """Initialize SimulationContext."""
        try:
            import isaaclab.sim as sim_utils
            sim_cfg = sim_utils.SimulationCfg(dt=self.dt)
            self.sim = sim_utils.SimulationContext(sim_cfg)
            self.sim.set_camera_view(eye=(2.0, 1.5, 1.8), target=(0.3, 0.0, 0.8))
            self.setup_scene()
            self.robot.load(stage=self.stage)
            self.task.setup(stage=self.stage)
            self.sim.reset()
            self._is_running = True
        except Exception as e:
            logger.error(f"Failed to launch IsaacSimEnvironment: {e}")

    def reset(self) -> Observation:
        """Reset simulation, robot, and task."""
        if self.sim is not None:
            self.sim.reset()
        self.robot.reset()
        self.task.reset()
        return self.get_observation()

    def step(self, action: np.ndarray) -> StepResult:
        """Step simulation with action."""
        self.robot.apply_action(action)
        if self.sim is not None:
            self.sim.step()
        if self.robot.articulation is not None:
            self.robot.articulation.update(self.dt)

        self.task.step_count += 1
        obs = self.get_observation()
        reward = self.task.compute_reward()
        done = self.task.is_done()
        info = {
            "success": self.task.is_success(),
            "step": self.task.step_count,
        }
        return StepResult(observation=obs, reward=reward, done=done, info=info)

    def get_observation(self) -> Observation:
        """Extract multi-modal observation."""
        robot_obs = self.robot.get_observation()
        # Create RGB frame (either from sensor camera or nominal frame)
        rgb_frame = np.full((540, 640, 3), 128, dtype=np.uint8)
        return self.obs_adapter.adapt(
            raw_rgb=rgb_frame,
            joint_state=robot_obs.get("joint_position"),
            gripper_state=robot_obs.get("gripper_position"),
            timestamp=robot_obs.get("timestamp", 0.0)
        )

    def close(self) -> None:
        """Shutdown."""
        self._is_running = False
