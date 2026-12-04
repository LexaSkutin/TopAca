"""UDP-сервер для приёма датаграмм с сообщениями и частями файла."""

import socket
import time

HOST = "127.0.0.1"
PORT = 9092
BUFFER_SIZE = 2048
OUTPUT_FILE = "received_udp.txt"


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as srv:
        srv.bind((HOST, PORT))
        srv.settimeout(5.0)
        print(f"[UDP-сервер] Слушаю датаграммы на {HOST}:{PORT}...")

        # 1. Приём сообщения
        msg_data, addr = srv.recvfrom(BUFFER_SIZE)
        start = time.perf_counter()
        print(f"[UDP-сервер] Сообщение от {addr[0]}:{addr[1]}: {msg_data.decode('utf-8')}")

        # 2. Приём чанков файла до маркера EOF
        chunks = []
        packets = 0
        while True:
            packet, _ = srv.recvfrom(BUFFER_SIZE)
            if packet == b"__EOF__":
                break
            chunks.append(packet)
            packets += 1

        file_bytes = b"".join(chunks)
        with open(OUTPUT_FILE, "wb") as f:
            f.write(file_bytes)

        elapsed_ms = (time.perf_counter() - start) * 1000
        srv.sendto(b"OK", addr)
        print(f"[UDP-сервер] Принято {packets} пакетов ({len(file_bytes)} байт) за {elapsed_ms:.2f} мс")


if __name__ == "__main__":
    main()
