#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Cosmos Robotics Lab: Universal Policy & Multi-Robot Simulation Runner."""

import argparse
import os
import sys
import yaml
import numpy as np

# Set project root
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def parse_arguments():
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Cosmos Robotics Lab: Multi-Humanoid & Robotic Arm Policy Evaluation Suite."
    )
    # Inspection flags (execute without launching simulator)
    parser.add_argument("--list-robots", action="store_true", help="List all registered robot platforms")
    parser.add_argument("--list-tasks", action="store_true", help="List all available manipulation benchmark tasks")
    parser.add_argument("--list-policies", action="store_true", help="List all supported policy backends")

    # Execution flags
    parser.add_argument("--robot", type=str, default="agibot_g1", help="Target robot ID (e.g. agibot_g1, unitree_g1, unitree_h1_2, fourier_gr1, franka_panda)")
    parser.add_argument("--policy", type=str, default="cosmos", help="Policy backend ID (e.g. cosmos, vla)")
    parser.add_argument("--task", type=str, default="banana_in_bowl", help="Task ID (e.g. banana_in_bowl, pick_place, object_reaching)")
    parser.add_argument("--config", type=str, default=None, help="Path to experiment YAML configuration")
    parser.add_argument("--remote-host", type=str, default="localhost", help="Remote policy server host")
    parser.add_argument("--remote-port", type=int, default=8000, help="Remote policy server port")
    parser.add_argument("--episodes", type=int, default=1, help="Number of evaluation episodes")
    parser.add_argument("--max-steps", type=int, default=500, help="Maximum simulation steps per episode")
    parser.add_argument("--headless", action="store_true", help="Run simulation in headless mode")
    parser.add_argument("--results-dir", type=str, default="results", help="Directory to store evaluation metrics")

    # If AppLauncher is available, let it add its arguments
    try:
        from isaaclab.app import AppLauncher
        AppLauncher.add_app_launcher_args(parser)
    except ImportError:
        pass

    return parser


def handle_inspection_flags(args) -> bool:
    """Handle listing flags and exit cleanly without starting physics engine."""
    from adapters.robot_registry import RobotRegistry
    from tasks.task_registry import TaskRegistry
    from policies.policy_registry import PolicyRegistry

    if args.list_robots:
        print("\n=================================================================")
        print("  COSMOS ROBOTICS LAB - REGISTERED ROBOT PLATFORMS")
        print("=================================================================")
        for r in RobotRegistry.list_metadata():
            print(f"  • {r['id']:15s} | {r['name']:32s} | DoF: {r['active_dof']:2d} | [{r['status']}]")
        print("=================================================================\n")
        return True

    if args.list_tasks:
        print("\n=================================================================")
        print("  COSMOS ROBOTICS LAB - BENCHMARK MANIPULATION TASKS")
        print("=================================================================")
        for tid in TaskRegistry.list_ids():
            task = TaskRegistry.get(tid)()
            print(f"  • {task.id:20s} | {task.name:30s} | {task.metadata.description}")
        print("=================================================================\n")
        return True

    if args.list_policies:
        print("\n=================================================================")
        print("  COSMOS ROBOTICS LAB - SUPPORTED POLICY BACKENDS")
        print("=================================================================")
        for pid in PolicyRegistry.list_ids():
            pol_cls = PolicyRegistry.get(pid)
            dummy = pol_cls()
            print(f"  • {pid:10s} | {dummy.metadata.name}")
        print("=================================================================\n")
        return True

    return False


def main():
    parser = parse_arguments()
    args, unknown = parser.parse_known_args()

    # If user just wants lists or help, do not start Isaac Sim
    if handle_inspection_flags(args):
        return

    # Load experiment configuration if provided
    if args.config and os.path.isfile(args.config):
        with open(args.config, "r", encoding="utf-8") as f:
            exp_cfg = yaml.safe_load(f) or {}
            args.robot = exp_cfg.get("robot", {}).get("id", args.robot)
            args.policy = exp_cfg.get("policy", {}).get("id", args.policy)
            args.task = exp_cfg.get("task", {}).get("id", args.task)
            args.episodes = exp_cfg.get("evaluation", {}).get("episodes", args.episodes)
            args.max_steps = exp_cfg.get("task", {}).get("max_steps", args.max_steps)
            args.remote_host = exp_cfg.get("policy", {}).get("host", args.remote_host)
            args.remote_port = exp_cfg.get("policy", {}).get("port", args.remote_port)

    # Launch Isaac Sim App
    from isaaclab.app import AppLauncher
    app_launcher = AppLauncher(args)
    simulation_app = app_launcher.app

    # Imports after Isaac Sim launch
    import torch
    from adapters.robot_registry import RobotRegistry
    from adapters.action_adapter import ActionAdapter, ActionAdapterConfig
    from tasks.task_registry import TaskRegistry
    from policies.policy_registry import PolicyRegistry
    from environments.isaac_sim.isaac_env import IsaacSimEnvironment
    from evaluation.evaluator import Evaluator
    from evaluation.logging import BenchmarkLogger

    print("\n" + "=" * 70)
    print("  COSMOS ROBOTICS LAB - PHYSICAL AI SIMULATION & EVALUATION")
    print("=" * 70)
    print(f"  Robot Platform: {args.robot}")
    print(f"  Policy Backend: {args.policy} (ws://{args.remote_host}:{args.remote_port})")
    print(f"  Benchmark Task: {args.task}")
    print(f"  Episodes:       {args.episodes}")
    print("=" * 70 + "\n")

    # 1. Instantiate Robot & Task
    robot = RobotRegistry.create(args.robot, asset_root=ROOT_DIR)
    task = TaskRegistry.create(args.task, asset_root=ROOT_DIR)

    # 2. Instantiate Environment
    env = IsaacSimEnvironment(robot=robot, task=task, dt=1.0 / 50.0, headless=args.headless)
    env.launch()

    # 3. Instantiate Policy & Action Adapter
    policy = PolicyRegistry.create(
        args.policy,
        host=args.remote_host,
        port=args.remote_port,
        action_dim=robot.action_space_dim
    )
    policy.connect()

    action_adapter = ActionAdapter(
        ActionAdapterConfig(robot_id=args.robot, policy_fps=15.0, sim_fps=50.0)
    )

    logger = BenchmarkLogger(log_dir=args.results_dir)
    evaluator = Evaluator(env=env, policy=policy, action_adapter=action_adapter, logger=logger)

    all_metrics = []
    for ep in range(1, args.episodes + 1):
        print(f"\n--- Episode {ep}/{args.episodes} ---")
        metrics = evaluator.run_episode(episode_id=ep, max_steps=args.max_steps)
        all_metrics.append(metrics)
        print(f"Episode {ep} completed in {metrics.total_steps} steps. Success: {metrics.success}")

    summary = logger.summarize_benchmark(all_metrics)
    print("\n" + "=" * 70)
    print("  BENCHMARK EVALUATION SUMMARY")
    print("=" * 70)
    for k, v in summary.items():
        print(f"  {k:25s}: {v}")
    print("=" * 70 + "\n")

    policy.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
