# Edge AI - Device - Sensor Integration Demo

A distributed edge-inference demo that models how constrained bare-metal sensor nodes can communicate through a gateway to a higher-level fusion system.
The project keeps the Cortex-M node focused on **sensor processing and local inference**, while a gateway handles protocol translation and Ethernet/UDP communication.

---
## This end-to-end demo shows a simulated distributed Edge AI pipeline running across four independent nodes.

* The Sensor Simulator, (which can be controlled througha Web-UI) generates live multidimensional sensor data and streams it to the Gateway Node.
* The gateway bridges network traffic to the simulated physical UART interface of a bare-metal Cortex-M edge device.
* The Bare-Metal Node performs local TinyML inference and returns the inference result through the gateway.
* Finally, the Sensor Fusion Node evaluates and aggregates the edge inference output for higher-level system decisions.
  
<img width="1520" height="708" alt="Recording2026-08-17221041-ezgif com-cut" src="https://github.com/user-attachments/assets/49728fff-924d-425c-a977-0d55a0c4827b" />

## Architecture

```text
[Streamlit Sensor Simulator] 
            | - UDP 
    [Gateway Container] 
            | - UART/serial 
[Bare-Metal Cortex-M3 Edge Node] 
            | - local inference 
    [Gateway Container] 
            | - UDP 
       [Fusion Node]
```

Communication is bidirectional, allowing the fusion layer to send commands or configuration back to the edge node through the gateway.

## What This Demonstrates

- Bare-metal Cortex-M3 firmware without Linux or an RTOS
- Local sensor preprocessing and inference
- UART-based communication for constrained embedded nodes
- Dockerized UDP - UART gateway
- Separation of embedded, gateway, and fusion responsibilities
- QEMU-based hardware simulation and repeatable sensor testing

## Why a Gateway?

Small sensor nodes do not necessarily need / have their own Ethernet/TCP/IP stack. They can use simple interfaces such as UART, RS-485, or CAN and let a more capable gateway provide Ethernet connectivity, protocol translation, routing, and aggregation.

This keeps the embedded firmware small while allowing the upstream system to evolve independently.

## Current Plan

- [x] Boot bare-metal Cortex-M3 firmware in QEMU
- [x] Streamlit sensor-data simulator
- [x] Run inference from fixed test vectors on the edge node
- [x] Add bidirectional UART communication
- [x] Build the UDP - UART gateway container
- [x] Connect simulator - gateway - edge node end-to-end
- [x] Add fusion-node result handling and feedback
- [ ] Add Sliders for each axis x,y,z to control values independently
- [ ] Add Slider for temperature
- [ ] Add Button to toggle single-step/continuous mode 
- [ ] Fix: currently transmission stops when changing values
- [ ] Docker Compose, improve build and run step

## Tech

**Rust - ARM Cortex-M3 - QEMU - Docker - Python - Streamlit - UART - UDP**




