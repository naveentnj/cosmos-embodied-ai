# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Robot Registry: Dynamic registration and instantiation of heterogeneous robots."""

from __future__ import annotations

import os
from typing import Any, Callable, Dict, List, Optional, Type
import yaml

from robots.base_robot import BaseRobot, RobotMetadata


class RobotRegistry:
    """Central registry for discovering, inspecting, and instantiating robots."""

    _registry: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def register(
        cls,
        robot_id: str,
        robot_cls: Type[BaseRobot],
        config_path: Optional[str] = None,
        metadata: Optional[RobotMetadata] = None,
    ) -> None:
        """Register a robot class and its configuration."""
        cls._registry[robot_id] = {
            "class": robot_cls,
            "config_path": config_path,
            "metadata": metadata,
        }

    @classmethod
    def get(cls, robot_id: str) -> Type[BaseRobot]:
        """Get the robot class registered for the given ID."""
        cls._ensure_initialized()
        if robot_id not in cls._registry:
            raise KeyError(
                f"Robot '{robot_id}' not found in registry. Available: {cls.list_ids()}"
            )
        return cls._registry[robot_id]["class"]

    @classmethod
    def get_config(cls, robot_id: str) -> Dict[str, Any]:
        """Load and return the YAML configuration dictionary for a robot."""
        cls._ensure_initialized()
        if robot_id not in cls._registry:
            raise KeyError(
                f"Robot '{robot_id}' not found in registry. Available: {cls.list_ids()}"
            )
        cfg_path = cls._registry[robot_id]["config_path"]
        if cfg_path and os.path.exists(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    @classmethod
    def create(cls, robot_id: str, stage: Any = None, **kwargs) -> BaseRobot:
        """Instantiate a robot by its ID."""
        cls._ensure_initialized()
        robot_cls = cls.get(robot_id)
        config = cls.get_config(robot_id)
        config.update(kwargs.get("config_override", {}))
        return robot_cls(config=config, stage=stage, **kwargs)

    @classmethod
    def list_ids(cls) -> List[str]:
        """List all registered robot IDs."""
        cls._ensure_initialized()
        return list(cls._registry.keys())

    @classmethod
    def list_metadata(cls) -> List[Dict[str, Any]]:
        """List detailed metadata for all registered robots."""
        cls._ensure_initialized()
        result = []
        for rid, entry in cls._registry.items():
            cfg = cls.get_config(rid)
            rsec = cfg.get("robot", {})
            ksec = cfg.get("kinematics", {})
            result.append({
                "id": rid,
                "name": rsec.get("name", rid),
                "manufacturer": rsec.get("manufacturer", "Unknown"),
                "total_joints": ksec.get("total_joints", 0),
                "active_dof": ksec.get("active_dof", 0),
                "status": rsec.get("status", "AVAILABLE")
            })
        return result

    @classmethod
    def _ensure_initialized(cls) -> None:
        """Auto-discover built-in robots if registry is empty."""
        if len(cls._registry) > 0:
            return

        pkg_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        robots_dir = os.path.join(pkg_root, "robots")

        # Built-in robot definitions
        builtins = [
            ("agibot_g1", "robots.agibot_g1", "AgiBotG1Robot", "robots/agibot_g1/config.yaml"),
            ("unitree_g1", "robots.unitree_g1", "UnitreeG1Robot", "robots/unitree_g1/config.yaml"),
            ("unitree_h1_2", "robots.unitree_h1_2", "UnitreeH1Robot", "robots/unitree_h1_2/config.yaml"),
            ("fourier_gr1", "robots.fourier_gr1", "FourierGR1Robot", "robots/fourier_gr1/config.yaml"),
            ("franka_panda", "robots.franka_panda", "FrankaPandaRobot", "robots/franka_panda/config.yaml"),
        ]

        for rid, mod_name, cls_name, cfg_rel in builtins:
            cfg_abs = os.path.join(pkg_root, cfg_rel)
            try:
                mod = __import__(mod_name, fromlist=[cls_name])
                robot_cls = getattr(mod, cls_name)
                cls.register(rid, robot_cls, config_path=cfg_abs)
            except Exception as e:
                # Still register config if class import fails outside Isaac Sim
                cls._registry[rid] = {
                    "class": None,
                    "config_path": cfg_abs,
                    "metadata": None
                }
