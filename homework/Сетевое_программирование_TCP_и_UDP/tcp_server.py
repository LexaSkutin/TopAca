"""TCP-сервер для приёма текстовых сообщений и файла."""

import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 9091
OUTPUT_FILE = "received_tcp.txt"


def recv_exact(conn: socket.socket, size: int) -> bytes:
    """Читает ровно size байт из TCP-потока."""
    chunks = []
    received = 0
    while received < size:
        data = conn.recv(min(4096, size - received))
        if not data:
            raise ConnectionError("Соединение закрыто до получения всех данных")
        chunks.append(data)
        received += len(data)
    return b"".join(chunks)


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"[TCP-сервер] Ожидание подключения на {HOST}:{PORT}...")

        conn, addr = srv.accept()
        with conn:
            print(f"[TCP-сервер] Подключён клиент {addr[0]}:{addr[1]}")
            start = time.perf_counter()

            # 1. Приём текстового сообщения
            msg_len = struct.unpack("!I", recv_exact(conn, 4))[0]
            message = recv_exact(conn, msg_len).decode("utf-8")
            print(f"[TCP-сервер] Получено сообщение: {message}")

            # 2. Приём файла
            file_len = struct.unpack("!I", recv_exact(conn, 4))[0]
            file_bytes = recv_exact(conn, file_len)
            with open(OUTPUT_FILE, "wb") as f:
                f.write(file_bytes)

            elapsed_ms = (time.perf_counter() - start) * 1000
            conn.sendall(b"OK")
            print(f"[TCP-сервер] Файл сохранён ({file_len} байт) за {elapsed_ms:.2f} мс")


if __name__ == "__main__":
    main()
