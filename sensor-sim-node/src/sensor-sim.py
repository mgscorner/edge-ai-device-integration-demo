import socket
import time
import struct
import numpy as np
import streamlit as st

# Network Configurations mapping to your QEMU boundary
GATEWAY_HOST = "host.docker.internal"
GATEWAY_PORT = 5005

st.title("🏭 Factory Edge AI: Live HIL Telemetry Dashboard")
st.write("Control the industrial sensor array stream directly into the bare-metal Rust emulator.")

# User Interface controls to manipulate the live data pipeline
anomaly_knob = st.slider("⚠️ Inject Machine Anomaly (Structural Degradation)", 0, 100, 0)
transmission_speed = st.slider("⏱️ Telemetry Transmission Delay (seconds)", 0.1, 2.0, 0.5)

# Generate a base baseline signal mimicking nominal operation [X, Y, Z, Temp]
base_signal = np.array([10, -5, 15, 5], dtype=np.int8)

# Start looping the data broadcast when the user clicks the button
if st.button("🚀 Start Live Telemetry Broadcast"):
    st.success(f"Streaming live sensor frames to QEMU on UDP port {GATEWAY_PORT}...")

    # Establish standard host socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    while True:
        # Generate random high-frequency environment noise
        vibration_noise = np.random.randint(-3, 4, size=4, dtype=np.int8)
        current_frame = base_signal + vibration_noise

        # If the user ramps up the slider, systematically inject critical anomaly scaling
        if anomaly_knob > 0:
            anomaly_offset = np.array([
                int(anomaly_knob * 0.8),  # Severe X-axis displacement
                int(anomaly_knob * -0.3), # Secondary Y-axis harmonic shift
                int(anomaly_knob * 0.9),  # Severe Z-axis displacement
                int(anomaly_knob * 0.4)   # Rising ambient bearing heat
            ], dtype=np.int8)
            current_frame = np.clip(current_frame + anomaly_offset, -128, 127).astype(np.int8)

        # Pack the 4 inputs into raw bytes (4 signed 8-bit integers = '4b')
        payload = struct.pack('4b', *current_frame)

        # Stream the packet over the boundary fence
        sock.sendto(payload, (GATEWAY_HOST, GATEWAY_PORT))

        st.write(f"Transmitting Frame: {list(current_frame)}")
        time.sleep(transmission_speed)
