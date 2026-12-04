"""FTP-клиент на ftplib: подключение к публичному серверу, авторизация и скачивание файла."""

from __future__ import annotations

import ftplib
import os
import time

FTP_HOST = os.getenv("FTP_HOST", "test.rebex.net")
FTP_PORT = int(os.getenv("FTP_PORT", "21"))
FTP_USER = os.getenv("FTP_USER", "demo")
FTP_PASS = os.getenv("FTP_PASS", "password")
REMOTE_FILE = os.getenv("FTP_FILE", "readme.txt")


def main() -> None:
    ftp = ftplib.FTP()
    print(f"[FTP-клиент] Шаг 1. Подключение к {FTP_HOST}:{FTP_PORT}...")
    ftp.connect(FTP_HOST, FTP_PORT, timeout=15)
    print("[FTP-клиент] Приветствие сервера:")
    for line in ftp.getwelcome().splitlines():
        print(f"  220 | {line}")

    print(f"\n[FTP-клиент] Шаг 2. Авторизация под учётной записью '{FTP_USER}'...")
    login_resp = ftp.login(FTP_USER, FTP_PASS)
    print(f"[FTP-клиент] Ответ сервера: {login_resp}")
    print(f"[FTP-клиент] Текущий каталог (PWD): {ftp.pwd()}")

    print("\n[FTP-клиент] Шаг 3. Получение списка файлов (LIST):")
    listing: list[str] = []
    ftp.retrlines("LIST", listing.append)
    for row in listing:
        print(f"  {row}")

    local_path = f"downloaded_{REMOTE_FILE}"
    print(f"\n[FTP-клиент] Шаг 4. Скачивание текстового файла '{REMOTE_FILE}' -> '{local_path}'...")
    start = time.perf_counter()
    with open(local_path, "wb") as f:
        transfer_resp = ftp.retrbinary(f"RETR {REMOTE_FILE}", f.write)
    elapsed_ms = (time.perf_counter() - start) * 1000
    size_bytes = os.path.getsize(local_path)

    print(f"[FTP-клиент] Статус передачи: {transfer_resp}")
    print(f"[FTP-клиент] Скачано {size_bytes} байт за {elapsed_ms:.2f} мс")

    quit_resp = ftp.quit()
    print(f"[FTP-клиент] Шаг 5. Сессия завершена (QUIT): {quit_resp}")

    print("\n[FTP-клиент] Содержимое скачанного файла:")
    print("-" * 55)
    with open(local_path, "r", encoding="utf-8", errors="replace") as f:
        print(f.read().strip())
    print("-" * 55)


if __name__ == "__main__":
    main()
