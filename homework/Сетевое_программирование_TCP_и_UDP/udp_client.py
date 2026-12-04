"""UDP-клиент для отправки сообщений и файла с замером времени и подсчётом датаграмм."""

from __future__ import annotations

import hashlib
import math
import os
import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 9092
CHUNK_SIZE = 1024
FILE_PATH = "test_file.txt"

MESSAGES = [
    "Привет, UDP-сервер! Сообщение №1: отправка без соединения.",
    "Сообщение №2: минимальные накладные расходы заголовка.",
    "Сообщение №3: начинаю отправку датаграмм файла.",
]


def main() -> None:
    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(f"Не найден тестовый файл: {FILE_PATH}")

    with open(FILE_PATH, "rb") as f:
        file_bytes = f.read()
    file_sha = hashlib.sha256(file_bytes).hexdigest()
    total_chunks = math.ceil(len(file_bytes) / CHUNK_SIZE)

    total_start = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(5.0)

        # 1. Отправка текстовых сообщений
        msg_start = time.perf_counter()
        for idx, msg in enumerate(MESSAGES, start=1):
            sock.sendto(f"MSG|{idx}|{msg}".encode("utf-8"), (HOST, PORT))
            print(f"[UDP-клиент] Отправлена датаграмма {idx}/{len(MESSAGES)}: {msg}")
        msg_ms = (time.perf_counter() - msg_start) * 1000

        # 2. Отправка файла чанками по CHUNK_SIZE байт
        file_start = time.perf_counter()
        for seq in range(total_chunks):
            chunk = file_bytes[seq * CHUNK_SIZE : (seq + 1) * CHUNK_SIZE]
            packet = b"DAT|" + struct.pack("!II", seq, total_chunks) + chunk
            sock.sendto(packet, (HOST, PORT))
        sock.sendto(f"EOF|{total_chunks}|{file_sha}".encode("utf-8"), (HOST, PORT))

        ack_text = sock.recvfrom(256)[0].decode("utf-8")
        file_ms = (time.perf_counter() - file_start) * 1000

    total_ms = (time.perf_counter() - total_start) * 1000
    speed_mb_s = (len(file_bytes) / (1024 * 1024)) / max(file_ms / 1000, 1e-6)
    status, rec_cnt, exp_cnt, rec_bytes, srv_ms = ack_text.split("|")

    print("-" * 55)
    print(f"[UDP-клиент] Время передачи сообщений:  {msg_ms:.3f} мс")
    print(f"[UDP-клиент] Размер файла:               {len(file_bytes)} байт ({total_chunks} датаграмм)")
    print(f"[UDP-клиент] Время передачи файла:       {file_ms:.3f} мс (скорость: {speed_mb_s:.2f} МБ/с)")
    print(f"[UDP-клиент] Общее время:                {total_ms:.3f} мс")
    print(f"[UDP-клиент] Ответ сервера: {status} | Доставлено пакетов: {rec_cnt}/{exp_cnt} ({rec_bytes} байт за {srv_ms} мс)")


if __name__ == "__main__":
    main()
