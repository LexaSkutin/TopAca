"""UDP-клиент для отправки сообщения и файла с замером времени."""

import socket
import time

HOST = "127.0.0.1"
PORT = 9092
CHUNK_SIZE = 1024
FILE_PATH = "test_file.txt"


def main() -> None:
    message = "Привет, сервер! Тестовая передача по UDP."
    with open(FILE_PATH, "rb") as f:
        file_bytes = f.read()

    start = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(5.0)
        sock.sendto(message.encode("utf-8"), (HOST, PORT))

        for offset in range(0, len(file_bytes), CHUNK_SIZE):
            sock.sendto(file_bytes[offset : offset + CHUNK_SIZE], (HOST, PORT))
        sock.sendto(b"__EOF__", (HOST, PORT))

        ack, _ = sock.recvfrom(64)

    elapsed_ms = (time.perf_counter() - start) * 1000
    print(f"[UDP-клиент] Сообщение и файл ({len(file_bytes)} байт) отправлены.")
    print(f"[UDP-клиент] Ответ сервера: {ack.decode('utf-8')} | Время передачи: {elapsed_ms:.2f} мс")


if __name__ == "__main__":
    main()
