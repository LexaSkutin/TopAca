"""TCP-клиент для отправки сообщения и файла с замером времени."""

import os
import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 9091
FILE_PATH = "test_file.txt"


def main() -> None:
    message = "Привет, сервер! Тестовая передача по TCP."
    msg_bytes = message.encode("utf-8")
    with open(FILE_PATH, "rb") as f:
        file_bytes = f.read()

    start = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((HOST, PORT))
        sock.sendall(struct.pack("!I", len(msg_bytes)) + msg_bytes)
        sock.sendall(struct.pack("!I", len(file_bytes)) + file_bytes)
        ack = sock.recv(16).decode("utf-8")

    elapsed_ms = (time.perf_counter() - start) * 1000
    print(f"[TCP-клиент] Сообщение и файл ({len(file_bytes)} байт) отправлены.")
    print(f"[TCP-клиент] Подтверждение сервера: {ack} | Время передачи: {elapsed_ms:.2f} мс")


if __name__ == "__main__":
    main()
