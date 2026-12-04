"""FTP-клиент на ftplib: подключение, авторизация, список файлов и скачивание .txt."""

import ftplib
import os

FTP_HOST = os.getenv("FTP_HOST", "test.rebex.net")
FTP_PORT = int(os.getenv("FTP_PORT", "21"))
FTP_USER = os.getenv("FTP_USER", "demo")
FTP_PASS = os.getenv("FTP_PASS", "password")
REMOTE_FILE = os.getenv("FTP_FILE", "readme.txt")


def main() -> None:
    ftp = ftplib.FTP()
    ftp.connect(FTP_HOST, FTP_PORT, timeout=10)
    print(f"[FTP-клиент] Подключено к {FTP_HOST}:{FTP_PORT}")
    print(f"[FTP-клиент] Приветствие: {ftp.getwelcome().splitlines()[0]}")

    ftp.login(FTP_USER, FTP_PASS)
    print(f"[FTP-клиент] Авторизация успешна (пользователь: {FTP_USER})")

    files = ftp.nlst()
    print(f"[FTP-клиент] Файлы в каталоге: {files[:8]}")

    local_path = f"downloaded_{REMOTE_FILE}"
    with open(local_path, "wb") as f:
        ftp.retrbinary(f"RETR {REMOTE_FILE}", f.write)

    with open(local_path, "r", encoding="utf-8", errors="replace") as f:
        preview = f.read(220).strip()

    ftp.quit()
    print(f"[FTP-клиент] Скачан файл '{local_path}' ({os.path.getsize(local_path)} байт)")
    print(f"[FTP-клиент] Начало файла:\n{preview}")


if __name__ == "__main__":
    main()
