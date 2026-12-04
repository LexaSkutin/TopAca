"""TCP-сервер для приёма текстовых сообщений и файла с проверкой целостности SHA-256."""

from __future__ import annotations

import hashlib
import signal
import socket
import struct
import sys
import time

HOST = "127.0.0.1"
PORT = 9091
OUTPUT_FILE = "received_tcp.txt"


def recv_exact(conn: socket.socket, size: int) -> bytes:
    """Читает ровно size байт из потокового TCP-сокета."""
    chunks: list[bytes] = []
    received = 0
    while received < size:
        data = conn.recv(min(8192, size - received))
        if not data:
            raise ConnectionError("Клиент закрыл соединение до завершения передачи")
        chunks.append(data)
        received += len(data)
    return b"".join(chunks)


def recv_packet(conn: socket.socket) -> bytes:
    """Читает кадр вида [4 байта длина][данные]."""
    raw_len = recv_exact(conn, 4)
    size = struct.unpack("!I", raw_len)[0]
    return recv_exact(conn, size)


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    """Принимает серию сообщений и файл от одного TCP-клиента."""
    print(f"[TCP-сервер] Подключён клиент {addr[0]}:{addr[1]}")
    session_start = time.perf_counter()

    # 1. Приём текстовых сообщений
    msg_count = struct.unpack("!I", recv_exact(conn, 4))[0]
    messages: list[str] = []
    for idx in range(1, msg_count + 1):
        text = recv_packet(conn).decode("utf-8")
        messages.append(text)
        print(f"[TCP-сервер] Сообщение {idx}/{msg_count}: {text}")

    # 2. Приём метаданных и файла
    expected_sha = recv_packet(conn).decode("utf-8")
    file_bytes = recv_packet(conn)
    with open(OUTPUT_FILE, "wb") as f:
        f.write(file_bytes)

    actual_sha = hashlib.sha256(file_bytes).hexdigest()
    integrity_ok = actual_sha == expected_sha
    elapsed_ms = (time.perf_counter() - session_start) * 1000

    status = "OK" if integrity_ok else "HASH_MISMATCH"
    reply = f"{status}|{len(file_bytes)}|{elapsed_ms:.3f}".encode("utf-8")
    conn.sendall(struct.pack("!I", len(reply)) + reply)

    print(
        f"[TCP-сервер] Файл сохранён в '{OUTPUT_FILE}' ({len(file_bytes)} байт) | "
        f"SHA-256: {'совпал' if integrity_ok else 'ошибка'} | Время: {elapsed_ms:.3f} мс"
    )


def main() -> None:
    once = "--once" in sys.argv
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        srv.settimeout(1.0)
        print(f"[TCP-сервер] Сервер запущен на {HOST}:{PORT} (Ctrl+C для остановки)...")

        try:
            while True:
                try:
                    conn, addr = srv.accept()
                except TimeoutError:
                    continue
                with conn:
                    handle_client(conn, addr)
                if once:
                    break
        except KeyboardInterrupt:
            print("\n[TCP-сервер] Работа остановлена пользователем.")


if __name__ == "__main__":
    main()
