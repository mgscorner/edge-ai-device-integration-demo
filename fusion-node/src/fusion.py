import os
import socket


HOST = "0.0.0.0"
PORT = int(
    os.getenv("FUSION_PORT", "5006")
)


sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM,
)

sock.bind(
    (HOST, PORT)
)

print(
    f"[fusion] Listening on UDP :{PORT}"
)


while True:

    data, address = sock.recvfrom(1024)

    if len(data) != 1:
        print(
            f"[fusion] Unexpected message length: "
            f"{len(data)}"
        )
        continue

    score = data[0]

    print(
        f"[fusion] Edge inference score: {score}"
    )

    if score > 50:
        print(
            "[fusion] WARNING: anomaly detected"
        )