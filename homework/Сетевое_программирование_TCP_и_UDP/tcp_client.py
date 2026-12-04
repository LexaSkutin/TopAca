"""TCP-клиент для отправки сообщений и файла с замером времени и проверкой целостности."""

from __future__ import annotations

import hashlib
import os
import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 9091
FILE_PATH = "test_file.txt"

MESSAGES = [
    "Привет, TCP-сервер! Сообщение №1: проверка канала.",
    "Сообщение №2: гарантированная доставка и порядок пакетов.",
    "Сообщение №3: начинаю передачу тестового файла.",
]


def send_packet(sock: socket.socket, data: bytes) -> None:
    """Отправляет кадр [4 байта длина][данные]."""
    sock.sendall(struct.pack("!I", len(data)) + data)


def recv_exact(sock: socket.socket, size: int) -> bytes:
    """Читает ровно size байт ответа."""
    chunks: list[bytes] = []
    received = 0
    while received < size:
        chunk = sock.recv(size - received)
        if not chunk:
            raise ConnectionError("Соединение закрыто сервером")
        chunks.append(chunk)
        received += len(chunk)
    return b"".join(chunks)


def main() -> None:
    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(f"Не найден тестовый файл: {FILE_PATH}")

    with open(FILE_PATH, "rb") as f:
        file_bytes = f.read()
    file_sha = hashlib.sha256(file_bytes).hexdigest()

    total_start = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        conn_start = time.perf_counter()
        sock.connect((HOST, PORT))
        conn_ms = (time.perf_counter() - conn_start) * 1000
        print(f"[TCP-клиент] Подключено к {HOST}:{PORT} за {conn_ms:.3f} мс")

        # 1. Отправка сообщений
        msg_start = time.perf_counter()
        sock.sendall(struct.pack("!I", len(MESSAGES)))
        for idx, msg in enumerate(MESSAGES, start=1):
            send_packet(sock, msg.encode("utf-8"))
            print(f"[TCP-клиент] Отправлено сообщение {idx}/{len(MESSAGES)}: {msg}")
        msg_ms = (time.perf_counter() - msg_start) * 1000

        # 2. Отправка файла и SHA-256
        file_start = time.perf_counter()
        send_packet(sock, file_sha.encode("utf-8"))
        send_packet(sock, file_bytes)
        ack_len = struct.unpack("!I", recv_exact(sock, 4))[0]
        ack_text = recv_exact(sock, ack_len).decode("utf-8")
        file_ms = (time.perf_counter() - file_start) * 1000

    total_ms = (time.perf_counter() - total_start) * 1000
    speed_mb_s = (len(file_bytes) / (1024 * 1024)) / max(file_ms / 1000, 1e-6)
    status, srv_bytes, srv_ms = ack_text.split("|")

    print("-" * 55)
    print(f"[TCP-клиент] Время передачи сообщений: {msg_ms:.3f} мс")
    print(f"[TCP-клиент] Размер файла:              {len(file_bytes)} байт (SHA-256: {file_sha[:16]}...)")
    print(f"[TCP-клиент] Время передачи файла:      {file_ms:.3f} мс (скорость: {speed_mb_s:.2f} МБ/с)")
    print(f"[TCP-клиент] Общее время (с connect):   {total_ms:.3f} мс")
    print(f"[TCP-клиент] Подтверждение сервера:     {status} (принято {srv_bytes} байт за {srv_ms} мс)")


if __name__ == "__main__":
    main()
