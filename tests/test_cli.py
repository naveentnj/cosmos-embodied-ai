# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Cosmos Robotics Lab Developers

"""Tests for CLI Argument Parser and inspection commands."""

import pytest
from run import parse_arguments, handle_inspection_flags


def test_cli_parser_defaults():
    parser = parse_arguments()
    args = parser.parse_args([])
    assert args.robot == "agibot_g1"
    assert args.policy == "cosmos"
    assert args.task == "banana_in_bowl"
    assert args.episodes == 1


def test_cli_inspection_flags():
    parser = parse_arguments()

    args_robots = parser.parse_args(["--list-robots"])
    assert handle_inspection_flags(args_robots) is True

    args_tasks = parser.parse_args(["--list-tasks"])
    assert handle_inspection_flags(args_tasks) is True

    args_policies = parser.parse_args(["--list-policies"])
    assert handle_inspection_flags(args_policies) is True
