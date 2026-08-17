# edge-ai-device-integration-demo

# Factory Edge Sensor AI Demo

A distributed edge-inference demo that models how constrained bare-metal sensor nodes can communicate through a gateway to a higher-level fusion system.

The project keeps the Cortex-M node focused on **sensor processing and local inference**, while a gateway handles protocol translation and Ethernet/UDP communication.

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
- [ ] Run inference from fixed test vectors on the edge node
- [ ] Add bidirectional UART communication
- [ ] Build the UDP - UART gateway container
- [ ] Connect simulator - gateway - edge node end-to-end
- [ ] Add fusion-node result handling and feedback

## Tech

**Rust - ARM Cortex-M3 - QEMU - Docker - Python - Streamlit - UART - UDP**

