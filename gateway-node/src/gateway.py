import os
import socket
import time


UDP_LISTEN_HOST = "0.0.0.0"
UDP_LISTEN_PORT = int(
    os.getenv("SENSOR_PORT", "5005")
)

UART_HOST = os.getenv(
    "UART_HOST",
    "host.docker.internal",
)

UART_PORT = int(
    os.getenv("UART_PORT", "7000")
)

FUSION_HOST = os.getenv(
    "FUSION_HOST",
    "host.docker.internal",
)

FUSION_PORT = int(
    os.getenv("FUSION_PORT", "5006")
)


def connect_uart():
    while True:
        try:
            sock = socket.create_connection(
                (UART_HOST, UART_PORT)
            )

            print(
                f"[gateway] Connected to edge node "
                f"{UART_HOST}:{UART_PORT}"
            )

            return sock

        except OSError as error:
            print(
                f"[gateway] Edge node unavailable: {error}"
            )

            time.sleep(1)


udp_in = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM,
)

udp_in.bind(
    (UDP_LISTEN_HOST, UDP_LISTEN_PORT)
)

udp_out = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM,
)

uart = connect_uart()

print(
    f"[gateway] Listening for sensor data "
    f"on UDP :{UDP_LISTEN_PORT}"
)


while True:

    sensor_data, sender = udp_in.recvfrom(1024)

    if len(sensor_data) != 4:
        print(
            f"[gateway] Ignoring {len(sensor_data)} byte packet"
        )
        continue

    values = [
        int.from_bytes(
            bytes([byte]),
            byteorder="big",
            signed=True,
        )
        for byte in sensor_data
    ]

    print(
        f"[gateway] Sensor {values}"
    )

    try:
        uart.sendall(sensor_data)

        result = uart.recv(1)

        if not result:
            raise ConnectionError(
                "Edge-node UART connection closed"
            )

    except (OSError, ConnectionError) as error:

        print(
            f"[gateway] UART connection lost: {error}"
        )

        try:
            uart.close()
        except OSError:
            pass

        uart = connect_uart()
        continue


    score = result[0]

    print(
        f"[gateway] Inference score {score}"
    )

    udp_out.sendto(
        result,
        (FUSION_HOST, FUSION_PORT),
    )