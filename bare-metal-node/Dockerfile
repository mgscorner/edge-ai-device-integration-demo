# =========================================================================
# STAGE 1: Bare-Metal Firmware Compilation Environment
# =========================================================================
FROM rust:1.85-slim-bookworm AS builder

# Install target requirements for cross-compilation
RUN rustup target add thumbv7m-none-eabi

WORKDIR /usr/src/
COPY . .

# Build the safe bare-metal release binary
RUN cargo build --release --target thumbv7m-none-eabi

# =========================================================================
# STAGE 2: Minimal Virtual Hardware Emulation Runtime
# =========================================================================
FROM debian:bookworm-slim AS bare-metal-node

# Install only the light virtual machine hardware emulator components
RUN apt-get update && apt-get install -y \
    qemu-system-arm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy the statically compiled ELF binary from the builder layer
COPY --from=builder /usr/src/target/thumbv7m-none-eabi/release/bare-metal-node .

# Execute QEMU hardware emulation automatically on container startup
ENTRYPOINT ["qemu-system-arm", "-cpu", "cortex-m3", "-machine", "lm3s6965evb", "-display", "none", "-monitor", "none",\ 
            "-serial", "tcp:0.0.0.0:7000,server=on,wait=off", "-semihosting-config", "enable=on,target=native", "-kernel", "bare-metal-node"]
#ENTRYPOINT ["qemu-system-arm", "-cpu", "cortex-m3", "-machine", "lm3s6965evb", "-nographic", "-semihosting-config", "enable=on,target=native", "-kernel", "bare-metal-node"]