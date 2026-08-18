import socket
import time

# Sensor simulator -> Gateway
UDP_LISTEN_IP = "0.0.0.0"
UDP_LISTEN_PORT = 5005

# Gateway -> QEMU UART
UART_HOST = "host.docker.internal"
UART_PORT = 7000

# Gateway -> Fusion node
FUSION_HOST = "host.docker.internal"
FUSION_PORT = 5006


def connect_uart():
    while True:
        try:
            sock = socket.create_connection((UART_HOST, UART_PORT))
            print(f"[gateway] UART connected to {UART_HOST}:{UART_PORT}")
            return sock
        except OSError as e:
            print(f"[gateway] UART not ready: {e}")
            time.sleep(1)


udp_in = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp_in.bind((UDP_LISTEN_IP, UDP_LISTEN_PORT))

udp_out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

uart = connect_uart()

print(f"[gateway] Listening for sensor UDP on port {UDP_LISTEN_PORT}")

while True:
    sensor_data, sender = udp_in.recvfrom(1024)

    if len(sensor_data) != 4:
        print(
            f"[gateway] Ignoring packet with {len(sensor_data)} bytes; expected 4"
        )
        continue

    signed_values = [
        int.from_bytes(bytes([b]), byteorder="big", signed=True)
        for b in sensor_data
    ]

    print(f"[gateway] Sensor data: {signed_values}")

    try:
        # Send the same 4 raw bytes to the Cortex-M UART.
        uart.sendall(sensor_data)

        # Current Rust node returns exactly one inference-score byte.
        result = uart.recv(1)

        if not result:
            raise ConnectionError("UART connection closed")

    except (OSError, ConnectionError) as e:
        print(f"[gateway] UART connection lost: {e}")

        try:
            uart.close()
        except OSError:
            pass

        uart = connect_uart()
        continue

    score = result[0]

    print(f"[gateway] Inference result: {score}")

    udp_out.sendto(result, (FUSION_HOST, FUSION_PORT))