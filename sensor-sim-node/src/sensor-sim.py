import os
import socket
import time
import struct
import numpy as np
import streamlit as st

# Network Configurations mapping to your QEMU boundary
GATEWAY_HOST = os.getenv("GATEWAY_HOST", "gateway-node")
GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", "5005"))

MAX_LOG_LINES = 20

# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
if "tx_log" not in st.session_state:
    st.session_state.tx_log = []


if "tx_count" not in st.session_state:
    st.session_state.tx_count = 0

# session state initialization
if "chart_data" not in st.session_state:
    st.session_state.chart_data = np.zeros((20, 3)) # Keeps last 20 readings for X, Y, Z


# ---------------------------------------------------------
def sensor_changed():
    # Only send immediately if we aren't already streaming continuously
    if not st.session_state.get("continuous_toggle", True):
        send_frame() 




# ---------------------------------------------------------
def add_log(message: str):
    timestamp = time.strftime("%H:%M:%S")

    st.session_state.tx_log.append(
        f"{timestamp}  {message}"
    )

    st.session_state.tx_log = (
        st.session_state.tx_log[-MAX_LOG_LINES:]
    )


@st.cache_resource
# ---------------------------------------------------------
def get_socket():
    return socket.socket(socket.AF_INET, socket.SOCK_DGRAM, )


# ---------------------------------------------------------
# Sensor frame
# ---------------------------------------------------------
def current_sensor_values():
    return [
        st.session_state.sensor_x,
        st.session_state.sensor_y,
        st.session_state.sensor_z,
        st.session_state.sensor_temp,
    ]


def send_frame():
    values = current_sensor_values()

    # Four signed 8-bit values
    payload = struct.pack("4b", *values, )

    get_socket().sendto(payload, (GATEWAY_HOST, GATEWAY_PORT), )

    st.session_state.tx_count += 1

    hex_data = " ".join(f"{byte:02X}"
        for byte in payload
    )
    print(f"TX #{st.session_state.tx_count:04d} " f"{values}  |  {hex_data}")
    add_log(f"TX #{st.session_state.tx_count:04d} " f"{values}  |  {hex_data}")
    new_row = np.array([[values[0], values[1], values[2]]])
    st.session_state.chart_data = np.vstack([st.session_state.chart_data[1:], new_row])


# ---------------------------------------------------------
# UI
# ---------------------------------------------------------
with st.sidebar:
    st.header("Transmission Controls")
    #continuous = st.toggle("Continuous transmission", value=True, key="continuous_toggle")
    # Move interval and buttons here too...

st.set_page_config(page_title="Edge Sensor Simulator", page_icon="📡", layout="wide",)
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)
st.caption(
    "Interactive 3-axis vibration and temperature source "
    "for the edge AI integration demo."
)

st.title("📡 Edge Sensor Simulator")
with st.sidebar:
    st.subheader("Sensor Values")
    # ---------------------------------------------------------
    # Transmission controls
    # ---------------------------------------------------------
    control_a, control_b, control_c = st.columns(3)

    with control_a:
        continuous = st.toggle("Continuous transmission", value=True, key="continuous_toggle")

    with control_b:
        interval = st.slider("Interval (seconds)", min_value=0.1, max_value=2.0,
                                value=0.5, step=0.1, disabled=not continuous, )

    with control_c:
        st.write("")
        st.write("")

        if st.button("Send single frame", use_container_width=True, ):
            send_frame()

    st.divider()

    col_x, col_y, col_z, col_temp = st.columns(4)

    with col_x:
        st.slider("X Axis", -128, 127, 10, key="sensor_x", on_change=sensor_changed, )

    with col_y:
        st.slider("Y Axis", -128, 127, -5, key="sensor_y", on_change=sensor_changed, )

    with col_z:
        st.slider("Z Axis", -128, 127, 15, key="sensor_z", on_change=sensor_changed, )

    with col_temp:
        st.slider("Temperature °C",-40, 100, 5, key="sensor_temp", on_change=sensor_changed, )

    st.divider()

# ---------------------------------------------------------
# Independent transmission fragment
# ---------------------------------------------------------
run_every = interval if continuous else None


@st.fragment(run_every=interval if continuous else None)
def transmitter():
    if continuous:
        send_frame()
    status_a, status_b = st.columns(2)
    with status_a:
        st.metric("Frames transmitted", st.session_state.tx_count, )
    with status_b:
        st.metric("Mode", "Continuous" if continuous else "On change", )
    st.line_chart(st.session_state.chart_data,  height=220)
    st.caption(f"UDP → {GATEWAY_HOST}:{GATEWAY_PORT}" )
    st.text_area("Protocol Output", value="\n".join(st.session_state.tx_log), height=120, disabled=True, )


transmitter()