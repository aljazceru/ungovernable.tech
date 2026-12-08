---
title: "Swarm Robotics: Coordination Without a Controller"
slug: swarm-robotics
type: explainer
pillars: [mesh]
readiness: experimental
description: "How groups of drones and robots coordinate through local sensing and simple rules, why that suits off-grid and resilient systems, and how mature it is."
dek: "A swarm is a group of robots that coordinate through what each one can sense and hear nearby, with no central controller and no dependence on the internet. Mostly research and demos today, with a useful open-source toolbox."
updated: 2026-12-08
created: 2026-11-29
origin: original
related: [compare-open-source-swarm-projects, getting-started-with-swarm-robotics, off-grid-networks, lora-mesh-field-guide, meshtastic, reticulum, internet-shutdown-preparedness, off-grid-power-and-antennas, compare-off-grid, local-first-crdts, openmanet]
aliases: ["Swarming technology", "Multi-drone coordination", "Open-source robot swarms", "Multi-robot coordination", "Drone swarms", "Swarm intelligence", "Multi-agent robotics"]
tags: ["swarm", "drones", "multi-robot", "decentralized", "ros2", "flocking", "mesh", "explainer"]
---

## Summary

Swarm robotics is the study and engineering of many simple robots, usually drones or small wheeled vehicles, that produce coordinated group behavior from **local rules**: each robot reacts to its own sensors and to what nearby neighbors do or say. No robot is in charge, and there is no ground station whose failure ends the mission. The same idea shows up across this library. A [LoRa mesh](/kb/meshtastic/) keeps working when one node dies. A [local-first app](/kb/local-first-crdts/) keeps working without its server. A swarm applies that design to machines that move. (Not to be confused with [Swarm](/kb/swarm/), the Ethereum storage network.)

This entry is a map of what exists, what is possible and how mature it is. It is not a build manual; for hands-on steps see [Getting Started with Swarm Robotics](/guides/getting-started-with-swarm-robotics/), and for a project-by-project comparison see [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/). The scope is civilian, research and education work.

## Why it belongs on a resilience site

- **No single point of control.** A central controller is also a central point of failure, of jamming, and of coercion. Decentralized coordination removes a dependency that centralized designs share.
- **Works when links do not.** Real radio links are lossy, slow and short-ranged. Systems built for that from the start, such as [vswarm](/kb/compare-open-source-swarm-projects/), which uses no inter-agent communication at all, are the swarm equivalent of the [off-grid networks](/kb/off-grid-networks/) this library covers.
- **Scales by adding cheap parts.** The research bet is that many small, inexpensive, replaceable units can match one large, fragile one. Fieldwork on mapping with nano-drones found that mapping time fell as agents were added (see [the swarm project comparison](/kb/compare-open-source-swarm-projects/)).
- **Same constraints as the mesh pillar.** Low bandwidth, intermittent links, tight power budgets and no infrastructure are exactly the conditions [Meshtastic](/kb/meshtastic/), [Reticulum](/kb/reticulum/) and [off-grid power](/guides/off-grid-power-and-antennas/) design for.

## How a swarm coordinates

Most open-source swarm work combines a few classic building blocks:

| Building block | Idea | Typical source |
|---|---|---|
| **Flocking** | Each agent steers by three local rules: keep apart, match neighbors' heading, stay close. | Reynolds, *Flocks, herds and schools* (1987); Olfati-Saber, *Flocking for multi-agent dynamic systems* (2006) |
| **Formation control** | Agents hold assigned positions relative to neighbors or to a virtual shape. | Oh, Park and Ahn, *A survey of multi-agent formation control* (2015) |
| **Consensus** | Agents repeatedly average information with neighbors until they agree on a value, such as a heading, a meeting point or a target. | Olfati-Saber and Murray, *Consensus problems in networks of agents with switching topology and time-delays* (2004) |
| **Coverage control** | Agents spread out to divide an area among themselves. | Cortés et al., *Coverage control for mobile sensing networks* (2004) |
| **Collision avoidance** | Local rules or safety filters keep agents apart and away from obstacles. | Control barrier functions; potential-field methods |

The first two are well understood in simulation. The hard parts are everything outside it: sensing neighbors reliably, tolerating delayed or dropped messages, and staying safe when one unit fails.

## Communication is the constraint

A swarm is a distributed system with moving nodes, so it inherits distributed-systems problems.

- **Explicit communication** (Wi-Fi, [LoRa](/guides/lora-mesh-field-guide/), ESP-NOW) lets robots share state, but bandwidth is tiny and links drop as robots move. ESP-NOW, Espressif's connectionless Wi-Fi protocol, carries up to 250 bytes per packet in v1.0 (v2.0 raises this to 1470 bytes), which is enough for a position and a few flags and not for video or maps. LoRa is slower still. Design messages as small, periodic, loss-tolerant state updates, not as reliable streams.
- **Implicit communication** replaces messages with sensing. Each robot watches its neighbors with cameras or range sensors and infers what it needs. [vswarm](/kb/compare-open-source-swarm-projects/) does this for drones; its authors report decentralized flocking from onboard vision with no inter-agent communication and no visual markers.
- **Shared infrastructure** (GPS, a motion-capture room, a ground computer) is the easy route and most lab demonstrations use it. It is also the dependency most likely to be missing in a disaster, or to fail under jamming.

The survey by Coppola, McGuire, De Wagter and de Croon, *A survey on swarming with micro air vehicles: fundamental challenges and constraints* (2020), is the survey to start with on how sensing, communication and onboard computing limit real swarms.

## What it can be used for

These are research and early-deployment directions, not mature products:

- **Search and rescue.** Many cheap units can cover a collapsed building or a wooded area faster than one, and losing a unit does not end the mission. Research systems have flown teams through cluttered forests using only onboard sensing and planning (the EGO-Swarm project in the [comparison](/kb/compare-open-source-swarm-projects/)).
- **Mapping.** ETH Zürich's nano-drone project builds a shared map from several nano-drones with a 35 g payload budget, with no external infrastructure and all processing on tiny microcontrollers.
- **Environmental monitoring.** Spread-out sensors that adapt their positions, for instance to hold a coverage pattern over a changing area.
- **Communications relays.** A mobile node can extend a mesh into a gap. The research question is how to place and keep relays connected with little bandwidth. A [Meshtastic](/kb/meshtastic/) or [Reticulum](/kb/reticulum/) node is the natural payload, but practical, tested deployments are scarce, so treat this as an open direction.
- **Education.** Wheeled platforms such as HeRoSwarm and simulators such as ARGoS make multi-robot algorithms teachable at low cost.

## Maturity: an honest read

- **Simulation is mature; the field is not.** Several projects run well in Gazebo. Few have been flown outdoors by many drones without a ground station, and the sim-to-real gap is large.
- **Many "swarms" are centrally run.** The widely used Crazyswarm2 stack, for example, runs a server on a ground computer that talks to every Crazyflie through radio dongles. That is a fine research testbed and a poor model of a resilient system.
- **Maintenance is uneven.** Of the ten projects in [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/), two (Aerostack2 and Crazyswarm2) are actively developed and two (ARGoS and Buzz) are maintained slowly. ROS2swarm says outright that it is no longer maintained, and vswarm, Nano Swarm Mapping and EGO-Swarm are paper code with no recent development. HeRoSwarm is a lab release with little activity, and Flockwork is a weeks-old single-author repository. The table gives dates. Published decentralized outdoor flocking experiments involve tens of drones, for example the 30-drone flock validated by Vásárhelyi et al. (2018).
- **Rating: experimental.** Useful as a toolbox and a research map; do not build anything life-critical on it.

## Which stacks actually coordinate without a controller

This section and the ones after it, through Evidence at a glance, were added on 30 November 2026 from a sourced review of the open-source stacks. They test the open-source stacks against the idea above: coordination that keeps working when the ground station, the cloud or the motion-capture room is gone.

| Stack | What actually coordinates | Positioning the docs require or accept | What a lost link does |
|-------|---------------------------|----------------------------------------|------------------------|
| Aerostack2 | A per-drone ROS 2 stack under its own namespace. The Gazebo example launches a separate ground station. Peer coordination without that station is a 2026 research extension, not the core. | Onboard estimators, GPS missions, or a motion-capture system writing into the state estimator. The site does not publish an agent count. | A ground-station coordinator is a single point of failure. The SwarmLink paper says so, then adds a layer the core does not ship. |
| ROS2swarm | Local LiDAR or IR patterns on each robot. A ROS 2 topic on the shared network starts every robot. Unmaintained since the 2026-08-03 README notice. | Onboard range sensors for the movement patterns. No outdoor aerial positioning story. | Voting patterns need the network. The package is on EOL ROS 2 distros. |
| vswarm | Onboard vision. The paper's claim is flocking with no inter-agent communication and no fiducial markers. | Onboard cameras. Relative localization from known physical size. | Lost radio does not stop flocking, because there is no inter-agent radio. Lost vision does. Repo last pushed 2022-08-09. |
| ETH nano swarm mapping | Onboard SLAM fusion on each Crazyflie. A grounded bridge drone sends the initial take-off. | Flow deck plus four tiny depth sensors. Motion capture is optional ground truth, not the map. | Mapping does not need an external positioning room. Start still uses a radio bridge. Demonstrated swarm is 4, not the comms sketch of 20. |
| HeRoSwarm | Lab ground robots with Wi-Fi, Bluetooth, and a Raspberry Pi Zero running ROS. | Local proximity, IMU, and wheel odometry, per the README capability list. | A lab platform. Not a field mesh. |
| Crazyswarm2 | A ROS 2 server on a ground computer, talking to Crazyflies over Crazyradio. | Motion capture is the documented default. Lighthouse, Loco, and the Flow deck are alternatives. Flow is relative and can conflict with absolute coordinates. | Lost radio or lost mocap (if that is the source) removes the server's picture. Docs warn that unicast packets are sometimes lost. |
| PX4 and ArduPilot | A ground station, or one leader whose position is forwarded. Not peer consensus. | GPS or the simulator. Follow mode needs telemetry from a named lead system id. | Follow mode holds if the lead goes quiet or too far. Mission Planner's swarm screen, if closed, leaves followers at the last commanded point. |
| Open-RMF | A centralized traffic-schedule database, plus fleet adapters that negotiate. The contrast case. | Whatever the vendor fleet already uses, indoors, on a route graph. | The schedule node is the conflict detector. The FAQ's worst case is a real deadlock, not a peer handover. |
| Gazebo and ROS 2 | Simulator and middleware. Not a coordination protocol. | n/a | A shared ROS 2 network can command robots that are not yours. Crazyswarm2 says so. |

"Swarm" in a README often means "more than one robot namespace." That is not decentralization. This note uses four tests, and a stack passes one only when a doc or a paper says so:

1. Is there a central controller or a ground station in the launch path?
2. Does positioning come from outside the robot (motion capture, a survey of base stations, a leader's GPS relayed by a laptop)?
3. Can a peer keep a civilian job going on local sensing and a thin radio after that outside piece is gone?
4. What count was actually flown, as opposed to a simulator ID space or a comms sketch?

## Stack by stack

### Aerostack2

[aerostack2/aerostack2](https://github.com/aerostack2/aerostack2). GitHub API, 2026-11-30: 416 stars, not a fork, BSD-3-Clause, default branch `main`, pushed 2026-11-26. Latest release **1.1.3**, published 2025-07-23. The three commits on 2026-11-25 and 2026-11-26 are docs and CI (`#1076`, `#1077`, `#1079`), not a coordination change. The README's own adjective is "Swarm ready." Ignore it. The citation the README asks for is Fernandez-Cortizas et al., arXiv:[2303.18237](https://arxiv.org/abs/2303.18237) (2023). This update did not re-read that preprint.

The current docs at [aerostack2.org/docs](https://aerostack2.org/docs) say each drone runs its own copy of the stack under its own namespace, so one drone and a swarm are built the same way, and that the stack runs on laptops and onboard computers. The homepage says it has been used to fly several heterogeneous drones at once, indoors and outdoors. Neither page gives a number. "Several" is not a measurement.

The inter-process communications page in the Aerostack2 docs ([as2 communications](https://aerostack2.org/docs/concepts/as2-communications)) is about one robot: motion reference, actuator commands, sensor measurements, self localization, and an emergency channel. External devices, "such as a motion capture system," publish into the state estimator on that robot. That is an input, not a peer protocol.

The shipped multi-drone example says the quiet part. [aerostack2/project_gazebo](https://github.com/aerostack2/project_gazebo) README, read 2026-11-30: launch the per-drone nodes with `./launch_as2.bash`, then "Launch aerostack2 nodes for the ground station" with `./launch_ground_station.bash`. The swarm flag is `-m` on both. A swarm mission is `python3 mission_swarm.py`, after the swarm has been launched. Namespacing is real. The ground station is still a separate process in the example that the project calls a swarm.

Peer coordination without that station is a paper, not a release. arXiv:[2607.24482](https://arxiv.org/abs/2607.24482), published 2026-07-27, Guillermo GP-Lenza, Miguel Fernandez-Cortizas, Martin Molina, Pascual Campoy, "Distributed Coordination for Resilient Multi-UAV Remote Sensing: A Photovoltaic Inspection Case Study." The abstract: a centralized ground-station coordinator is a single point of failure, because a lost link or a station fault leaves sensing gaps. SwarmLink is "an inter-agent communication infrastructure that non-invasively extends any existing aerial framework" and, applied to Aerostack2, needs "zero modifications to the Aerostack2 core and no ground-station involvement during the mission." Their transport in that integration is ROS 2 DDS. They do not claim Aerostack2 already did this. This note does not extract the auction.

Civilian job it can actually support: a research mission you write yourself, in simulation or on a platform the project already flies (the site names Crazyflie, Tello, DJI, PX4). It is not a search-and-rescue product and not an off-grid mesh. Fail closed: if the mission script or the ground station is the coordinator, a lost link is a gap, which is the failure the 2026 paper is written against. One failed peer is not reassigned by the core.

### ROS2swarm

[ROS2swarm/ROS2swarm](https://github.com/ROS2swarm/ROS2swarm). API, 2026-11-30: 121 stars, Apache-2.0, pushed 2026-08-03, no GitHub releases. The newest commit that day is "Clarify package maintenance status in README." The README says "Currently, the package is not further maintained." The previous behavior commit in the API window is 2023-08-25. Version string in the README is 1.2.0. Supported ROS 2 lines named there are Dashing, Foxy, and Galactic, all end-of-life. The ICRA 2022 paper named in the README refers to version 1.0.0. This update did not re-read that paper.

What the README does specify: movement patterns (aggregation, attraction, dispersion, minimalist flocking, random walk) use LiDAR or IR on TurtleBot3, Jackal, or Thymio. `start_robot.sh` starts one physical robot. `start_command.sh` "Starts behavior execution on all robots in the network" by publishing once to `/swarm_command`. Voting patterns (voter model, majority rule) are a separate domain and need that network. A hardware protection layer is started to prevent collisions.

So the movement logic can be local sensing. The start signal, and any voting, are a shared ROS 2 graph. There is no thin long-range radio in this repo. Fail closed: an unmaintained stack on a dead distro fails closed before the radio does. One failed peer is not discussed as a recovery protocol.

### vswarm

[lis-epfl/vswarm](https://github.com/lis-epfl/vswarm). API, 2026-11-30: 91 stars, MIT, pushed 2022-08-09, only release **v1.1** the same day ("First release with DOI update"). Requirements in the README: Ubuntu 18.04 and ROS Melodic. That tree is stale. The paper is the artifact.

README, first sentence: the package "enables decentralized vision-based control of drone swarms without relying on inter-agent communication or visual fiducial markers." Modules: visual detection, relative localization from camera parameters and known physical size, multi-target tracking, Reynolds-style flocking. The documented sim launch is three drones. The ground commands `vswarm takeoff` and `vswarm offboard` start the onboard algorithm. Default migration is a square of predefined waypoints, not a plan the peers negotiate.

Schilling, Schiano, and Floreano, "Vision-based Drone Flocking in Outdoor Environments," arXiv:[2012.01245](https://arxiv.org/abs/2012.01245) v2 (2021-02-16), RA-L 2021, [DOI 10.1109/LRA.2021.3062298](https://doi.org/10.1109/LRA.2021.3062298). Abstract, read 2026-11-30: evaluated with a group of three real quadcopters, outdoors, substantial background clutter. The introduction contrasts this with light shows whose motion "is centrally controlled by a ground computer that precomputes their trajectories and continuously monitors their positions."

Civilian job: outdoor flocking of a handful of camera-equipped quadcopters, as a 2021 research result, not as software you should deploy from an unmaintained Melodic tree. Fail closed: no inter-agent radio, so a lost radio does not dissolve the flock; a blinded camera does. The waypoint square and the takeoff command still come from outside the flock. One failed peer is outside the abstract's claim. Three is the demonstrated count. Do not scale it.

### ETH nano swarm mapping

[ETH-PBL/Nano_Swarm_Mapping](https://github.com/ETH-PBL/Nano_Swarm_Mapping). API, 2026-11-30: 64 stars, GPL-3.0, pushed 2025-03-15, no releases. The README quotes the paper and is the source for the numbers below.

Friess, Niculescu, Polonelli, Magno, and Benini, "Fully Onboard SLAM for Distributed Mapping With a Swarm of Nano-Drones," arXiv:[2309.03678](https://arxiv.org/abs/2309.03678), IEEE Internet of Things Journal 2024, [DOI 10.1109/JIOT.2024.3367451](https://doi.org/10.1109/JIOT.2024.3367451). README quotation of that work: 35 g class, four 64-pixel depth sensors, fusion by iterative closest point and graph SLAM on an ARM Cortex-M with 192 kB of memory, no external infrastructure for the map, field results in three mazes with up to 4 nano-UAVs, 12 cm mapping accuracy, mapping time inversely proportional to the number of agents. The same paragraph says the framework "scales linearly in terms of communication bandwidth and onboard computational complexity, supporting communication between up to 20 nano-UAVs and mapping of areas up to 180 m2" with a configuration that needs 50 kB. Four is the field result. Twenty and 180 m2 are a scaling claim for that configuration, not a flight log.

Hardware the README lists: Crazyflie 2.1, a custom time-of-flight deck, Flow deck v2, and an optional active motion-capture marker deck. The getting-started text also says a grounded bridge drone, flashed separately, is used to monitor peer-to-peer traffic and "to send the initial take-off commands." Optional Vicon is ground truth, not the map.

Civilian job: distributed indoor mapping on nano-drones, which is the one result in this note that matches "no external infrastructure" for the job itself. It is not search and rescue, and it is not a communications relay. Fail closed: if the bridge that sends take-off is absent, the README's own start path does not run. After that, fusion is onboard. One failed peer costs coverage; the README's proportionality claim is the reason, not a recovery protocol. The radio is Crazyflie peer-to-peer, not LoRa and not [Meshtastic](/kb/meshtastic/).

### HeRoSwarm

[herolab-uga/heroswarmv2](https://github.com/herolab-uga/heroswarmv2). API, 2026-11-30: 33 stars, MIT, pushed 2025-11-13, no releases. The README capability list: proximity, RGB, sound, IMU, altitude, humidity and pressure; Wi-Fi and Bluetooth; a Raspberry Pi Zero that can run ROS; wheel odometry; inductive or magnetic charging. The design paper it cites is arXiv:[2211.03014](https://arxiv.org/abs/2211.03014), Starks, Gupta, Oruganti, and Parasuraman, IEEE/SICE SII 2023. This update did not re-read that paper. The README's formation image is a lab pattern of 9 robots. That is a lab count, not a field deployment.

Civilian job: a miniature ground-robot teaching and research platform. It does not leave the room as an off-grid network. This note does not extract demonstration procedures.

### Crazyswarm2

GitHub still marks [IMRCLab/crazyswarm2](https://github.com/IMRCLab/crazyswarm2) as a fork. API, 2026-11-30: `fork: true`, parent and source both `USC-ACTLab/crazyswarm`. The parent's README, same day: "This repository is not actively maintained anymore. For new projects, please consider Crazyswarm2." Parent: 380 stars, pushed 2026-10-28, not archived. The fork is the development line, not a mirror. Fork stats are not the parent's: 268 stars, 136 forks, pushed 2026-11-23, MIT, no GitHub releases. Newest commit that day is a merge of teleoperation improvements (`#912`). Docs title on [imrclab.github.io/crazyswarm2](https://imrclab.github.io/crazyswarm2/): "Crazyswarm2 1.0a1". The docs cite Preiss, Hönig, Sukhatme, and Ayanian, "Crazyswarm: A large nano-quadcopter swarm," ICRA 2017, [DOI 10.1109/ICRA.2017.7989376](https://doi.org/10.1109/ICRA.2017.7989376). Semantic Scholar confirmed the title and year; the publisher elided the abstract, so this note does not repeat a vehicle count from memory.

The overview page: the crazyflie server "connects multiple Crazyflies with one or more Crazyradio PA dongles." Services include takeoff, land, go-to, trajectory upload, and an emergency motor-off, addressed either to all connected aircraft or to one prefix. That is a ground computer with a radio dongle, not a peer mesh.

Positioning, from the usage page, read 2026-11-30. Motion capture is configured in `motion_capture.yaml` with a type (`optitrack`, `vicon`, `qualisys`, or another supported system) and the hostname of the computer running the vendor software. Onboard alternatives exist and are documented: Loco positioning, Lighthouse, and the Flow deck. The same page says the Flow deck "provides a relative positioning estimate and might conflict when you are flying with crazyswarm2 if you are flying with absolute coordinates." The motion-capture node is on in the launch file by default. So "can fly without a mocap room" is true only if you switch positioning and accept the relative-estimate caveat. The documented default is the room.

The front page warning: "Sometimes unicast packets get lost, which is a known firmware bug." The FAQ: Crazyswarm2 uses broadcast when it can, "to require fewer radios per Crazyflie," while the official Bitcraze SDK uses unicast. This update did not find a documented aircraft-per-dongle count, and does not invent one.

Platform firmware [bitcraze/crazyflie-firmware](https://github.com/bitcraze/crazyflie-firmware): 1,583 stars, GPL-3.0, pushed 2026-11-27. Latest stable release **2026.08**, published 2026-08-20. No commits with author date on or after 2026-11-29. [bitcraze/crazyflie-lib-python](https://github.com/bitcraze/crazyflie-lib-python) 0.1.34 was published 2026-09-30.

Civilian job: indoor lab flight of nano-quadcopters, including teleoperation, which the November commits were about. Not outdoor search and rescue. Fail closed: lost Crazyradio, or lost mocap if that is the source, and the server no longer has a command path or a position. One failed peer is a gap in the server's robot list, not a reallocation protocol. The docs also warn that on a shared lab network you can control other robots unless `ROS_LOCALHOST_ONLY=1` and each user picks a distinct `ROS_DOMAIN_ID` between 0 and 101. That is an address, not a key.

### PX4 and ArduPilot

These are autopilots. Multi-vehicle support is not a swarm protocol. Read them before calling either decentralized.

**PX4.** [PX4/PX4-Autopilot](https://github.com/PX4/PX4-Autopilot): 13,113 stars, BSD-3-Clause, pushed 2026-11-29. Stable release **v1.18.0**, published 2026-11-24. The release body (7,377 characters) contains no match for "swarm" or "multi-vehicle." Commits since 2026-11-29 are documentation and translations, including Crowdin passes, not a coordination change.

[Multi-Vehicle Simulation](https://docs.px4.io/main/en/simulation/multi-vehicle-simulation) is a simulator menu: Gazebo, Gazebo Classic, FlightGear, SIH. The FlightGear page says that setup is for testing multi-vehicle support in QGroundControl and MAVSDK, and that swarm simulations with many vehicles should use Gazebo Classic instead. "Swarm" there means "many simulated instances," and the next sentence is about computer vision features the simulator has. The Gazebo Classic page: each instance gets a MAVLink system id, system id 1 is skipped, and "the 254-vehicle limitation occurs because mavlink `MAV_SYS_ID` only supports 255 vehicles in the same network." QGroundControl connects to the instances. A ground station that can see 254 system ids is not 254 peers coordinating.

**ArduPilot.** [ArduPilot/ardupilot](https://github.com/ArduPilot/ardupilot): 16,452 stars, GPL-3.0, pushed 2026-11-29. **Copter-4.7.3**, and the matching Plane, Rover, Sub, Tracker, and AP_Periph tags, were published 2026-11-19. The `since=2026-11-29` commit query returned an author date of 2026-10-14, not a new swarm feature. Do not treat `pushed_at` as a release.

[Mission Planner swarming](https://ardupilot.org/planner/docs/swarming.html) calls itself an "experimental beta implementation, which is admittedly neither easy to use nor 100% reliable." The mechanism, in that page's words: the planner opens multiple MAVLink connections and passes GPS position from a leader, flying in any mode, to followers in Guided mode. "The GPS position of the leader is adjusted by a set offset and then sent to the followers as a series of dynamic waypoints." The laptop is the controller. Fail closed, same page: closing the swarming screen stops it, and because the followers are in Guided, "the quad will just sit at the last commanded location."

[Follow mode](https://ardupilot.org/copter/docs/follow-mode.html) is the onboard variant. The lead vehicle's position "must be published to the vehicle in Follow mode using a telemetry system." `FOLL_SYSID` must be set; "0" means no lead and Follow is inactive. `FOLL_TIMEOUT`: if no messages arrive within that many seconds, the follower gives up and holds. `FOLL_DIST_MAX`: if the lead is farther than that, the follower gives up and holds. The page recommends telemetry radios with mesh networking and names DroneBridge ESP32. [Multi-vehicle flying](https://ardupilot.org/copter/docs/common-multi-vehicle-flying.html) is explicit that one ground station monitors and controls many vehicles, and that the page's own example "has been greatly surpassed by" a 50-plane ground-station demonstration. That citation is the docs' comparison. It is not a peer protocol, and this note does not extract how it was flown.

Civilian job: ordinary GPS aircraft under a pilot or a ground station, including a leader-follower offset if you accept a telemetry path and a hold-in-place failure. Not an off-grid swarm. One failed peer is a missing icon on the ground station, unless you have built something the firmware does not ship.

### Open-RMF

[open-rmf/rmf](https://github.com/open-rmf/rmf). API, 2026-11-30: 471 stars, Apache-2.0, pushed 2026-11-12. README: "The Open-RMF platform for multi-fleet robot management." ROS 2 distros named there: Humble, Jazzy, Kilted, Rolling. Latest release tag **release-jazzy-240617**, published 2024-06-17. The core implementation repo [open-rmf/rmf_ros2](https://github.com/open-rmf/rmf_ros2) reported `pushed_at` 2026-11-30; the newest commit on `main` is 2026-11-27, "Merge pull request #576" (cancel-releases interruptions). No swarm feature hides in that gap. This note does not invent a 30 November change.

The book is the architecture, and it is the contrast case. [RMF Core](https://osrf.github.io/ros2multirobotbook/rmf-core.html): "The traffic schedule is a centralized database of all the intended robot traffic trajectories in a facility." Fleet managers must report itineraries. When the database sees a conflict, fleet adapters negotiate, and "a third-party judge (deployed by the system integrator) will choose the set of proposals." [The simulation chapter](https://osrf.github.io/ros2multirobotbook/simulation.html) names the `rmf_traffic_schedule` node as the holder of that database. The [FAQ](https://osrf.github.io/ros2multirobotbook/rmf-core_faq.html) is honest about the design pressure: vendors do not want to share a computer, so the protocol is distributed across machines, but the schedule those machines report to is still central. Worst case in that FAQ: if negotiations keep failing, "the robots may experience a real-life deadlock."

Civilian job: indoor multi-fleet traffic in a building that already has doors, lifts, and a route graph. Not a field mesh, not a disaster network, and not a substitute for [OpenMANET](/kb/openmanet/) or [Meshtastic](/kb/meshtastic/). Fail closed: lose the schedule node and conflict detection stops; a failed negotiation can stall the fleets rather than hand control to a neighbor.

### Gazebo and ROS 2

[gazebosim/gz-sim](https://github.com/gazebosim/gz-sim): 1,598 stars, Apache-2.0, pushed 2026-11-27. Latest release **gz-sim 10.0.0** ("Gazebo Sim 10: Jetty"), published 2025-10-14. It is the simulator PX4 and Open-RMF demos run in. A world with many models is not a protocol.

[ros2/ros2](https://github.com/ros2/ros2): 6,363 stars, pushed 2026-11-27, license field empty in the API payload. Newest releases in the first API page: Humble Hawksbill patch 15, published 2026-09-14; ROS Lyrical Luth patch 2, published 2026-08-08. ROS 2 is the bus Aerostack2, Crazyswarm2, ROS2swarm, and Open-RMF already use. Default DDS discovery is not an identity system. The Crazyswarm2 usage warning is the concrete statement: on a shared network, restrict ROS to the local machine or you may control other robots.

## Radios, named and limited

None of the aerial repos above use LoRa as the coordination plane. Crazyflie URIs in the Crazyswarm2 usage page look like `radio://0/80/2M/E7E7E7E7E7`. That is a 2.4 GHz Crazyradio address, not a mesh route.

ESP-NOW is not the control plane of those repos either. ArduPilot's Follow page names DroneBridge ESP32 as a telemetry mesh, which is still a pipe into a ground station or a lead vehicle. Espressif's own limits, IDF v6.1.1 header `esp_now.h` and the [ESP-NOW page](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_now.html), read 2026-11-30: connectionless vendor-specific Wi-Fi action frames, default rate 1 Mbps, v1 payload max 250 bytes (`ESP_NOW_MAX_DATA_LEN`), v2 max 1,470 bytes (`ESP_NOW_MAX_DATA_LEN_V2`), at most 20 peers (`ESP_NOW_MAX_TOTAL_PEER_NUM`), at most 6 encrypted peers (`ESP_NOW_MAX_ENCRYPT_PEER_NUM`). Those caps are why it is a sensor bus, not a fleet.

LoRa, as [Meshtastic](/kb/meshtastic/) already records from the project's radio-setting docs: Long Fast, the usual preset, is about 1.07 kbps, and airtime limits push a payload toward ~230 bytes. That is a text mesh. It is not a formation-control loop. Delay on that radio is seconds, not a stabilizer period. A vehicle and a LoRa node can be in the same place. The coordination stacks in this note do not route [Meshtastic](/kb/meshtastic/) or [Reticulum](/kb/reticulum/) packets, and this note does not describe carrying one.

## Civilian jobs, and where each one fails closed

| Job | Stack that has actually shown it | Where it fails closed |
|-----|----------------------------------|------------------------|
| Indoor mapping, no external positioning room | ETH nano swarm, up to 4 Crazyflies, three mazes, 12 cm | Start still wants the grounded radio bridge. After that, a dead peer costs area, it does not elect a new mapper. |
| Outdoor flocking without inter-agent radio | vswarm, 3 real quadcopters, 2021 | Blind the cameras and it stops. The repo that reproduces it has not moved since 2022. |
| Indoor nano-quad formation under a server | Crazyswarm2, mocap room or a documented onboard substitute | Lost dongle, lost mocap, or the known unicast loss. Hold or fall is the server's problem, not a neighbor's. |
| GPS leader-follower | ArduPilot Follow, or Mission Planner's beta swarm screen | Quiet lead, or a closed swarm window: hold the last point. The laptop or the lead radio is the trust root. |
| Multi-drone mission you wrote | Aerostack2 namespaces, ground station in the example | Lost station. Peer reassignment is the 2026 paper, not release 1.1.3. |
| Building traffic among vendor fleets | Open-RMF | Central schedule. Deadlock if negotiation fails. |
| Disaster communications relay | None of these | A relay is a separate radio stack. See [Meshtastic](/kb/meshtastic/), [Reticulum](/kb/reticulum/), [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/). |
| Search and rescue | None of these, as a swarm | A PX4 or ArduPilot aircraft under a ground station can fly outdoors. That is an autopilot, not peer coordination, and it is not a rescue procedure. |

## Trade-offs

| Choice | What you get | What you give up |
|--------|----------------|------------------|
| Ground station plus namespaces (Aerostack2 example, Crazyswarm2 server, Mission Planner) | One computer can see every robot and can stop them. Debuggable. Matches the docs. | The computer and its radio are a single point of failure and a single point of compromise. |
| Motion-capture room (Crazyswarm2 default) | Centimeter-class positions for dozens of lab experiments, which is why the 2017 line of work exists. | The room is the positioning oracle. Leave the room and the default launch is the wrong tool. |
| Onboard vision, no inter-agent radio (vswarm) | Flocking survives a radio blackout. Three real aircraft, outdoors, 2021. | No shared map, no task handover, and a frozen Melodic tree. Waypoints still come from outside. |
| Onboard mapping on a 35 g Crazyflie (ETH) | The only "no external infrastructure" mapping result in this set. 12 cm, 4 aircraft. | A grounded bridge still starts the flight. Twenty aircraft is a bandwidth sketch. |
| Autopilot multi-vehicle (PX4, ArduPilot) | Real outdoor aircraft, GPS, a pilot, a huge maintenance community. PX4 v1.18.0 and Copter 4.7.3 are current. | Coordination is the ground station or a forwarded leader position. 254 is a MAVLink id limit in simulation. |
| Open-RMF | Heterogeneous indoor fleets that refuse to share a brain can still share a schedule. | The schedule is central. The newest named release tag is from 2024-06-17. |
| Calling any of this a mesh | A shared word with [Meshtastic](/kb/meshtastic/) and [Reticulum](/kb/reticulum/). | Nothing in the packet path. Different radios, different jobs. |

## Attack surface

No stack in this note has a cryptographic identity between peers. Positions are the product, and they move in the clear on the lab network, the Crazyradio, or the ground-station telemetry.

- **The server is the fleet.** Crazyswarm2's server can address takeoff, land, go-to, and a motor-off to every connected aircraft or to one. A laptop on that radio is not a delegate. It is the controller.
- **Motion capture is a trusted oracle.** The usage page points `motion_capture.yaml` at a vendor hostname. A lost camera, or a wrong rigid-body assignment, is a wrong position for every robot using that stream. The Flow deck alternative is relative and the docs say it can conflict with absolute coordinates.
- **ROS 2 domain id is not a key.** Crazyswarm2 tells you to set `ROS_LOCALHOST_ONLY` on a shared network specifically so you do not control someone else's robots. `ROS_DOMAIN_ID` is an integer from 0 to 101. Anyone who can publish on that graph can publish a setpoint. SROS2 is not what these launches turn on.
- **Crazyradio addresses are not authentication.** The URI is an address plus a rate. The project itself warns that unicast packets are sometimes lost. Loss here is a safety bug, not a privacy feature.
- **A ground station that goes quiet does not land the aircraft.** ArduPilot Follow holds. Mission Planner's swarm screen, once closed, leaves followers at the last Guided point. "Fail closed" in these docs is often "hover where you were told," which is still a vehicle in the air.
- **Open-RMF's schedule is a map of everyone's intentions.** The book calls it a centralized database of future trajectories. A compromised schedule, or a judge that always favors one participant, picks who waits. The FAQ's deadlock is the availability failure.
- **Simulator scale is not field scale.** PX4's 254-vehicle cap is `MAV_SYS_ID`. Gazebo Sim 10 will happily host a world. Neither is a demonstration that those vehicles flew.
- **Metadata is the mission.** Relative positions, GPS follow targets, and ROS topics are the coordination signal. There is no mix, no gift wrap, and no claim of anonymity in any of these docs.
- **An unmaintained tree is an attack surface.** ROS2swarm's last act was to say it is unmaintained, on distros that no longer receive fixes. vswarm's last push is 2022-08-09, on Ubuntu 18.04.

## Papers behind the stack-by-stack review

| ID | Date | What it supports |
|----|------|------------------|
| [DOI 10.1109/ICRA.2017.7989376](https://doi.org/10.1109/ICRA.2017.7989376) | 2017 | Crazyswarm, the lab nano-quad line Crazyswarm2 still cites. Abstract not available from Semantic Scholar (publisher elided it). No vehicle count repeated here. |
| [arXiv:2012.01245](https://arxiv.org/abs/2012.01245) v2 | 2021-02-16 | Three real quadcopters, outdoor vision flocking, no inter-agent communication. |
| [arXiv:2211.03014](https://arxiv.org/abs/2211.03014) | 2022 | HeRoSwarm hardware design, cited by the README. Abstract not re-read. |
| [arXiv:2303.18237](https://arxiv.org/abs/2303.18237) | 2023 | Aerostack2 framework paper, cited by the README. Abstract not re-read. |
| [arXiv:2309.03678](https://arxiv.org/abs/2309.03678) | v2 2025-05-31; journal 2024 | Onboard nano-drone mapping. Field count 4. Comms sketch 20. |
| [arXiv:2607.24482](https://arxiv.org/abs/2607.24482) | 2026-07-27 | SwarmLink on Aerostack2. Ground station is a single point of failure; the extension is not in the core. |

## Evidence at a glance

| Claim | Source | Read | Supports |
|-------|--------|------|----------|
| Per-drone namespace is not peer coordination | [project_gazebo README](https://github.com/aerostack2/project_gazebo) | 2026-11-30 | Separate ground-station launcher, `-m` on both |
| Core has no ground-station-free coordination | [arXiv:2607.24482](https://arxiv.org/abs/2607.24482) | 2026-11-30 | "zero modifications to the Aerostack2 core" |
| Vision flocking, 3 aircraft, no inter-agent radio | [arXiv:2012.01245](https://arxiv.org/abs/2012.01245) abstract | 2026-11-30 | Outdoor evaluation count |
| Onboard mapping, 4 aircraft, 12 cm, no external infrastructure for the map | [Nano_Swarm_Mapping README](https://github.com/ETH-PBL/Nano_Swarm_Mapping) quoting the paper | 2026-11-30 | Field result versus the 20-aircraft sketch |
| Take-off still uses a grounded bridge | same README, getting started | 2026-11-30 | Start path is not the fusion path |
| Crazyswarm2 server owns the radios | [overview](https://imrclab.github.io/crazyswarm2/overview.html) | 2026-11-30 | One or more Crazyradio dongles, all-or-one services |
| Mocap is the default; Flow can conflict | [usage](https://imrclab.github.io/crazyswarm2/usage.html) | 2026-11-30 | `motion_capture.yaml`; Flow caveat |
| Fork is the development line | parent README plus API `fork: true` | 2026-11-30 | USC-ACTLab/crazyswarm says use Crazyswarm2 |
| PX4 v1.18.0 did not ship a swarm feature | release body grep, 0 hits | 2026-11-30 | Published 2026-11-24 |
| 254 is a MAVLink id cap | [Gazebo Classic multi-vehicle](https://docs.px4.io/main/en/sim_gazebo_classic/multi_vehicle_simulation) | 2026-11-30 | Not a field count |
| Mission Planner swarm is a laptop | [swarming.html](https://ardupilot.org/planner/docs/swarming.html) | 2026-11-30 | Beta; Guided offsets; holds if the screen closes |
| Follow holds on silence | [follow-mode.html](https://ardupilot.org/copter/docs/follow-mode.html) | 2026-11-30 | `FOLL_TIMEOUT`, `FOLL_DIST_MAX` |
| Open-RMF schedule is central | [rmf-core.html](https://osrf.github.io/ros2multirobotbook/rmf-core.html) | 2026-11-30 | "centralized database" |
| ESP-NOW caps | `esp_now.h` at IDF v6.1.1 | 2026-11-30 | 20 peers, 6 encrypted, 250 / 1,470 bytes, 1 Mbps |
| ROS2swarm is unmaintained | README plus commit 1049932 | 2026-08-03 | Not a deployable stack |

## Dual use, stated plainly

Coordination software is dual-use. The control laws that let search-and-rescue drones spread out are mathematically the same ones used for any group of vehicles, and some projects restrict their licenses: Flockwork's license bars military use, which makes it source-available rather than open source in the OSI sense. This library covers civilian, research and education uses, documents public open-source work, and gives no guidance on weapons or on defeating safety systems. Multi-aircraft flight is regulated in most countries, often with strict limits on how many aircraft one pilot may fly, so check your national aviation authority before any outdoor test, and keep early work in simulation or indoors with safety nets.

## Where to go next

- Compare the actual projects, with licenses and activity: [Open-Source Swarm Projects Compared](/kb/compare-open-source-swarm-projects/).
- Start building, simulation first: [Getting Started with Swarm Robotics](/guides/getting-started-with-swarm-robotics/).
- Comms for constrained nodes: [LoRa Mesh Field Guide](/guides/lora-mesh-field-guide/), [Off-Grid Communication Compared](/kb/compare-off-grid/), [OpenMANET and Wi-Fi HaLow](/kb/openmanet/).
- The wider picture: [Off-Grid and Mesh Networks](/pillars/mesh/).

## Primary sources

- C. W. Reynolds, *Flocks, herds and schools: a distributed behavioral model*, SIGGRAPH 1987: <https://doi.org/10.1145/37402.37406>
- R. Olfati-Saber, *Flocking for multi-agent dynamic systems: algorithms and theory*, IEEE TAC 51(3), 2006: <https://doi.org/10.1109/TAC.2005.864190>
- K.-K. Oh, M.-C. Park, H.-S. Ahn, *A survey of multi-agent formation control*, Automatica 53, 2015: <https://doi.org/10.1016/j.automatica.2014.10.022>
- R. Olfati-Saber, R. M. Murray, *Consensus problems in networks of agents with switching topology and time-delays*, IEEE TAC 49(9), 2004: <https://doi.org/10.1109/TAC.2004.834113>
- G. Vásárhelyi et al., *Optimized flocking of autonomous drones in confined environments*, Science Robotics, 2018: <https://doi.org/10.1126/scirobotics.aat3536>
- J. Cortés, S. Martínez, T. Karatas, F. Bullo, *Coverage control for mobile sensing networks*, IEEE TRA 20(2), 2004: <https://arxiv.org/abs/math/0212212>
- M. Brambilla, E. Ferrante, M. Birattari, M. Dorigo, *Swarm robotics: a review from the swarm engineering perspective*, Swarm Intelligence 7, 2013: <https://doi.org/10.1007/s11721-012-0075-2>
- M. Coppola, K. N. McGuire, C. De Wagter, G. C. H. E. de Croon, *A survey on swarming with micro air vehicles: fundamental challenges and constraints*, Frontiers in Robotics and AI, 2020: <https://doi.org/10.3389/frobt.2020.00018>
- X. Zhou et al., *Swarm of micro flying robots in the wild*, Science Robotics, 2022: <https://doi.org/10.1126/scirobotics.abm5954>
- Espressif, *ESP-NOW* (ESP-IDF programming guide): <https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/network/esp_now.html>
- Crazyswarm2 documentation, *Overview*: <https://imrclab.github.io/crazyswarm2/overview.html>
- Aerostack2 docs: [aerostack2.org/docs](https://aerostack2.org/docs), [communications](https://aerostack2.org/docs/concepts/as2-communications), [project_gazebo](https://github.com/aerostack2/project_gazebo)
- PX4: [multi-vehicle simulation](https://docs.px4.io/main/en/simulation/multi-vehicle-simulation), [Gazebo Classic multi-vehicle](https://docs.px4.io/main/en/sim_gazebo_classic/multi_vehicle_simulation), release v1.18.0
- ArduPilot: [swarming](https://ardupilot.org/planner/docs/swarming.html), [follow mode](https://ardupilot.org/copter/docs/follow-mode.html), [multi-vehicle flying](https://ardupilot.org/copter/docs/common-multi-vehicle-flying.html)
- Open-RMF: [core](https://osrf.github.io/ros2multirobotbook/rmf-core.html), [FAQ](https://osrf.github.io/ros2multirobotbook/rmf-core_faq.html)
