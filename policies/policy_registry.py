# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Policy Registry: Dynamic registration and factory for policy backends."""

from __future__ import annotations

from typing import Any, Dict, List, Type

from policies.base_policy import BasePolicy
from policies.cosmos.cosmos_client import CosmosPolicy
from policies.vla.vla_client import VLAPolicy
from policies.wam.wam_client import WAMPolicy


class PolicyRegistry:
    """Central registry for discovering and creating policy instances."""

    _registry: Dict[str, Type[BasePolicy]] = {
        "cosmos": CosmosPolicy,
        "cosmos_wam": CosmosPolicy,
        "vla": VLAPolicy,
        "cosmos_reason_vla": VLAPolicy,
        "wam": WAMPolicy,
        "wam_edge": WAMPolicy,
        "wam_nano": WAMPolicy,
    }

    @classmethod
    def register(cls, policy_id: str, policy_cls: Type[BasePolicy]) -> None:
        """Register a new policy class."""
        cls._registry[policy_id] = policy_cls

    @classmethod
    def get(cls, policy_id: str) -> Type[BasePolicy]:
        """Get policy class by ID."""
        if policy_id not in cls._registry:
            raise KeyError(
                f"Policy '{policy_id}' not found. Available: {cls.list_ids()}"
            )
        return cls._registry[policy_id]

    @classmethod
    def create(cls, policy_id: str, host: str = "localhost", port: int = 8000, **kwargs) -> BasePolicy:
        """Instantiate a policy by ID."""
        policy_cls = cls.get(policy_id)
        return policy_cls(host=host, port=port, **kwargs)

    @classmethod
    def list_ids(cls) -> List[str]:
        """List all canonical policy IDs."""
        return ["cosmos", "vla", "cosmos_wam", "cosmos_reason_vla", "wam", "wam_edge", "wam_nano"]

