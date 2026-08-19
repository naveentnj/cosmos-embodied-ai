# Architecture & System Design

**Cosmos Robotics Lab** is an embodied AI and Physical AI simulation framework designed for multi-robot policy evaluation with **NVIDIA Cosmos 3 Edge World Action Models (WAM)**.

```mermaid
graph TD
    User["CLI / User Configuration"] --> Runner["Universal Runner (run.py)"]
    
    subgraph Registries
        RR["RobotRegistry"]
        PR["PolicyRegistry"]
        TR["TaskRegistry"]
    end
    
    Runner --> RR
    Runner --> PR
    Runner --> TR
    
    subgraph Execution Loop
        Env["Isaac Sim Environment"] --> |Raw Sensors| ObsAdapt["ObservationAdapter"]
        ObsAdapt --> |Standard Observation| Policy["Cosmos 3 Edge Policy (WAM)"]
        Policy --> |Predicted 32-step Trajectory| ActAdapt["ActionAdapter"]
        ActAdapt --> |Joint Mapping & Interpolation| RobotCtrl["Robot Actuators"]
        RobotCtrl --> |Physics Step| Env
    end
    
    Runner --> Env
    Runner --> Evaluator["Benchmark Evaluator"]
    Evaluator --> Results["JSON Metric Reports"]
```

## Key Architectural Principles

1. **Strict Decoupling:** The simulation loop does not contain hardcoded `if robot == "agibot"` checks. All robot-specific parameters (kinematic tree, limits, initial positions, joint names) are encapsulated in modular `BaseRobot` classes and YAML configs.
2. **Declarative Joint Mappings:** The `JointMapping` layer translates standard Cosmos 29D / 8D action tensors to physical robot joint spaces dynamically.
3. **Multi-Modal Observations:** `ObservationAdapter` standardizes RGB images, joint states, and gripper poses into uniform payloads.
4. **Policy Extensibility:** `BasePolicy` supports both remote WebSocket policies (Cosmos WAM) and direct in-process VLA models.
