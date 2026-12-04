"""Консольный WebSocket-клиент (RFC 6455) для обмена сообщениями в чате."""

import base64
import os
import socket
import struct
import sys
import time

HOST = "127.0.0.1"
PORT = 8765


def send_ws_text(sock: socket.socket, text: str) -> None:
    payload = text.encode("utf-8")
    mask = os.urandom(4)
    header = struct.pack("!BB", 0x81, 0x80 | len(payload)) + mask
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    sock.sendall(header + masked)


def recv_ws_text(sock: socket.socket) -> str:
    head = sock.recv(2)
    length = head[1] & 0x7F
    if length == 126:
        length = struct.unpack("!H", sock.recv(2))[0]
    return sock.recv(length).decode("utf-8", errors="replace")


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "Алиса"
    mode = sys.argv[2] if len(sys.argv) > 2 else "send"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(4.0)
        sock.connect((HOST, PORT))
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET / HTTP/1.1\r\nHost: {HOST}:{PORT}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("utf-8"))
        sock.recv(1024)
        print(f"[{name}] Подключён к ws://{HOST}:{PORT}")

        if mode == "send":
            time.sleep(0.3)
            msg = f"{name}: Всем привет в WebSocket-чате!"
            send_ws_text(sock, msg)
            print(f"[{name}] Отправлено -> {msg}")
        else:
            reply = recv_ws_text(sock)
            print(f"[{name}] Получено <- {reply}")
            ans = f"{name}: Привет! Сообщение получено."
            send_ws_text(sock, ans)
            print(f"[{name}] Отправлено -> {ans}")


if __name__ == "__main__":
    main()
