---
title: "Getting Started with Swarm Robotics"
slug: getting-started-with-swarm-robotics
type: guide
pillars: [mesh]
readiness: experimental
level: intermediate
time: "A weekend for the simulation steps"
description: "A simulation-first path into open-source multi-drone and multi-robot coordination: tools, algorithms, comms limits and when to move to hardware."
dek: "Start in simulation, learn five classic coordination methods, design for bad radio links, then scale to cheap hardware. Civilian, research and learning use."
updated: 2026-11-29
created: 2026-11-29
origin: original
related: [swarm-robotics, compare-open-source-swarm-projects, lora-mesh-field-guide, off-grid-networks, meshtastic, off-grid-power-and-antennas, building-a-mesh]
aliases: ["Learn swarm robotics", "Multi-drone simulation tutorial", "Swarm robotics roadmap"]
tags: ["swarm", "drones", "ros2", "gazebo", "simulation", "esp-now", "lora", "guide"]
---

## Summary

This is a learning path, not a recipe for any particular vehicle. You will get a multi-robot simulation running, implement the classic coordination algorithms, add realistic communication limits, and only then consider hardware. It assumes you can use Linux and a terminal and have seen ROS 2 before. For background read [Swarm Robotics: Coordination Without a Controller](/kb/swarm-robotics/); for project details and maintenance status see [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/).

## 1. Stay in simulation first

Simulation is where nearly all the learning happens, and a crash costs nothing.

- Install **ROS 2** (Humble or Jazzy, the releases most current projects target) and **[Gazebo](https://gazebosim.org/)**.
- Pick one starting point:
    - **[Aerostack2](https://aerostack2.org)**: a maintained multi-drone framework whose missions run in simulation and on aircraft. The best default.
    - **[PX4 multi-vehicle simulation](https://docs.px4.io/main/en/simulation/multi-vehicle-simulation.html)**: if you want the real flight-controller software in the loop.
    - **[ARGoS](https://www.argos-sim.info/)**: if you care about hundreds of simple robots rather than a few realistic drones.
    - **[Project Flockwork](https://github.com/Trigodil/Project-Flockwork)**: a small, readable, from-scratch ROS 2 and Gazebo example to learn from. It is experimental and simulation-only.
- Goal for this step: four to six simulated drones that take off, hold position and land from one script.

## 2. Implement the classic algorithms

Write each one yourself on top of a simulator before reaching for a library. Each has a standard reference.

1. **Leader-follower.** One agent follows a path; others hold an offset to it. Easiest to build and the weakest on resilience, since losing the leader ends the formation. ArduPilot's [Follow mode](https://ardupilot.org/copter/docs/follow-mode.html) is a real-world version of this.
2. **Virtual structure.** The formation is a rigid shape that moves as one body, and each agent tracks its slot in that shape. See the formation-control survey by [Oh, Park and Ahn](https://doi.org/10.1016/j.automatica.2014.10.022).
3. **Potential fields.** Goals attract and neighbors or obstacles repel. Simple and local, but agents can get stuck in local minima.
4. **Consensus.** Each agent repeatedly averages with its neighbors until the group agrees, for example on a heading or rendezvous point. Start with [Olfati-Saber and Murray (2004)](https://doi.org/10.1109/TAC.2004.834113).
5. **Flocking.** Separation, alignment and cohesion, from [Reynolds (1987)](https://doi.org/10.1145/37402.37406) and formalized by [Olfati-Saber (2006)](https://doi.org/10.1109/TAC.2005.864190).

For mission logic above these, **behavior trees** are a common choice, and Aerostack2 missions can be written in Python or as behavior trees. A sensible use is fail-safe logic, for example "if no neighbor is heard for several seconds, hold position".

For dividing an area among agents, see [Cortés et al. on coverage control](https://arxiv.org/abs/math/0212212).

## 3. Add the communication limits

Real swarms rarely have a clean network. Make the simulator model that before you trust any result.

- **Limit what you share.** Send small, periodic state messages (position, velocity, a status flag), not maps or video. ESP-NOW, a connectionless Wi-Fi protocol for ESP32 boards, carries up to 250 bytes per packet in v1.0 (v2.0 raises this to 1470 bytes), per [Espressif's documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/network/esp_now.html); LoRa is slower and smaller still (see the [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/)).
- **Inject faults.** Drop packets, add delay and cut random links in your simulation. Check that the formation degrades gracefully instead of oscillating or colliding.
- **Try sensing instead of messaging.** The [vswarm](https://github.com/lis-epfl/vswarm) paper shows flocking from onboard cameras with no inter-agent communication ([arXiv:2012.01245](https://arxiv.org/abs/2012.01245)).
- **Start with Wi-Fi for demos.** A plain Wi-Fi network is the easiest way to move from simulation to a bench test; then move to ESP-NOW or a mesh link once the algorithms work.
- **Think about the mesh itself.** If relays or long links matter, read [Off-Grid and Mesh Networks](/pillars/mesh/), [Building a Mesh](/guides/building-a-mesh/) and [Meshtastic](/kb/meshtastic/).

## 4. Scale up to hardware

Go in small steps, and keep every step indoors or inside a safety net until you trust the software.

| Step | Platform | Notes |
|---|---|---|
| Wheeled robots | [HeRoSwarm v2](https://github.com/herolab-uga/heroswarmv2) (open hardware, MIT) or a TurtleBot-class robot | Safest way to test real radios and sensing; ROS2swarm's patterns were built for ground robots |
| Micro-drones | Bitcraze Crazyflie with [Crazyswarm2](https://github.com/IMRCLab/crazyswarm2) | A common lab fleet. Control is centralized through Crazyradio dongles, which is fine for learning but not decentralized |
| Do-it-yourself micro-drones | [ESP-Drone](https://github.com/espressif/esp-drone) on ESP32 | Cheap; Wi-Fi-based; lower performance |
| Larger drones | Pixhawk-class autopilot running [PX4](https://github.com/PX4/PX4-Autopilot) or [ArduPilot](https://github.com/ArduPilot/ardupilot), plus a companion computer running ROS 2 | Where Aerostack2 and similar frameworks run. Needs proper range, safety procedures and legal clearance |

Power and radio hardware are a project of their own: see [Off-Grid Power and Antennas](/guides/off-grid-power-and-antennas/).

## 5. Read the research

- [Coppola et al., survey of swarming with micro air vehicles (2020)](https://doi.org/10.3389/frobt.2020.00018): the constraints on real swarms.
- [Brambilla et al., swarm robotics review (2013)](https://doi.org/10.1007/s11721-012-0075-2): the engineering view.
- [Friess et al., onboard SLAM with nano-drones](https://arxiv.org/abs/2309.03678): mapping on a 35 g budget.
- [Zhou et al., Science Robotics 2022](https://doi.org/10.1126/scirobotics.abm5954): a decentralized swarm flying through dense forest.

## Safety, law and dual use

Multi-vehicle flight is regulated in most countries, often with limits on how many aircraft one operator may control and where. Check your national aviation authority and local rules before any outdoor flight. Keep early tests in simulation or inside a netted room, use hardware kill switches and geofences, and never fly near people or crowds. This guide is for civilian, research and education use. Coordination algorithms are dual-use in general, and this library does not provide guidance on weaponizing them or defeating safety measures.

## Going further

- Compare every project in detail: [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/).
- Browse the [Buzz language](https://github.com/buzz-lang/Buzz) for a purely distributed way of programming swarms.
- Manage mixed fleets with [Open-RMF](https://www.open-rmf.org/), which focuses on interoperability and traffic, not swarm behavior.

## Primary sources

- Aerostack2: <https://aerostack2.org>
- PX4 multi-vehicle simulation: <https://docs.px4.io/main/en/simulation/multi-vehicle-simulation.html>
- ArduPilot Follow mode: <https://ardupilot.org/copter/docs/follow-mode.html>
- Gazebo: <https://gazebosim.org/>
- ARGoS: <https://www.argos-sim.info/>
- Espressif ESP-NOW: <https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/network/esp_now.html>
- Crazyswarm2: <https://imrclab.github.io/crazyswarm2/>
- Reynolds 1987: <https://doi.org/10.1145/37402.37406>
- Olfati-Saber 2006: <https://doi.org/10.1109/TAC.2005.864190>
- Olfati-Saber and Murray 2004: <https://doi.org/10.1109/TAC.2004.834113>
- Oh, Park and Ahn 2015: <https://doi.org/10.1016/j.automatica.2014.10.022>
- Cortés et al. 2004: <https://arxiv.org/abs/math/0212212>
- Coppola et al. 2020: <https://doi.org/10.3389/frobt.2020.00018>
- Brambilla et al. 2013: <https://doi.org/10.1007/s11721-012-0075-2>
- Friess et al. 2024: <https://arxiv.org/abs/2309.03678>
- Zhou et al. 2022: <https://doi.org/10.1126/scirobotics.abm5954>
