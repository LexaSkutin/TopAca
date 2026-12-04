"""Локальный тестовый SMTP-сервер на сокетах с полным логом диалога и разбором MIME-частей."""

from __future__ import annotations

import socket
import sys
from email import policy
from email.parser import BytesParser

HOST = "127.0.0.1"
PORT = 1025
EML_OUTPUT = "received_email.eml"


def inspect_eml(raw_email: bytes) -> None:
    """Разбирает принятое письмо по MIME-частям и выводит их структуру в консоль."""
    with open(EML_OUTPUT, "wb") as f:
        f.write(raw_email)

    msg = BytesParser(policy=policy.default).parsebytes(raw_email)
    print("\n" + "=" * 60)
    print(f"[SMTP-сервер] Письмо сохранено в '{EML_OUTPUT}' ({len(raw_email)} байт)")
    print(f"  Тема (Subject):   {msg.get('Subject')}")
    print(f"  От кого (From):   {msg.get('From')}")
    print(f"  Кому (To):        {msg.get('To')}")
    print("  Структура MIME-частей:")

    for idx, part in enumerate(msg.walk(), start=1):
        ctype = part.get_content_type()
        disp = part.get_content_disposition()
        fname = part.get_filename()
        if part.is_multipart():
            print(f"    [{idx}] Контейнер: {ctype}")
            continue
        payload = part.get_payload(decode=True) or b""
        if fname:
            print(f"    [{idx}] Вложение: {fname} ({ctype}, {len(payload)} байт)")
            print(f"         Содержимое: {payload.decode('utf-8', errors='replace').strip()}")
        else:
            preview = payload.decode("utf-8", errors="replace").strip().replace("\r\n", " ")
            print(f"    [{idx}] {ctype} ({disp or 'inline'}, {len(payload)} байт): {preview[:90]}")
    print("=" * 60)


def main() -> None:
    once = "--once" in sys.argv
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        srv.settimeout(1.0)
        print(f"[SMTP-сервер] Запущен на {HOST}:{PORT} (Ctrl+C для остановки)")

        try:
            while True:
                try:
                    conn, addr = srv.accept()
                except TimeoutError:
                    continue

                print(f"[SMTP-сервер] Входящее подключение от {addr[0]}:{addr[1]}")
                with conn:
                    conn.sendall(b"220 localhost SimpleSMTP ESMTP ready\r\n")
                    print("  S: 220 localhost SimpleSMTP ESMTP ready")
                    data_mode = False
                    data_chunks: list[bytes] = []
                    buf = b""

                    while True:
                        chunk = conn.recv(4096)
                        if not chunk:
                            break
                        if data_mode:
                            data_chunks.append(chunk)
                            joined = b"".join(data_chunks)
                            end_idx = joined.find(b"\r\n.\r\n")
                            if end_idx != -1:
                                raw_email = joined[:end_idx]
                                conn.sendall(b"250 2.0.0 OK: message accepted for delivery\r\n")
                                print(f"  S: 250 2.0.0 OK ({len(raw_email)} байт получено)")
                                data_mode = False
                                inspect_eml(raw_email)
                                buf = joined[end_idx + 5 :]
                                data_chunks.clear()
                        else:
                            buf += chunk
                            while b"\r\n" in buf:
                                line_b, buf = buf.split(b"\r\n", 1)
                                line = line_b.decode("utf-8", errors="replace")
                                print(f"  C: {line}")
                                upper = line.upper()
                                if upper.startswith("EHLO"):
                                    reply = b"250-localhost\r\n250-SIZE 10485760\r\n250 8BITMIME\r\n"
                                elif upper.startswith("HELO"):
                                    reply = b"250 localhost\r\n"
                                elif upper.startswith(("MAIL FROM:", "RCPT TO:")):
                                    reply = b"250 2.1.0 OK\r\n"
                                elif upper == "DATA":
                                    reply = b"354 End data with <CR><LF>.<CR><LF>\r\n"
                                    data_mode = True
                                elif upper == "QUIT":
                                    reply = b"221 2.0.0 Bye\r\n"
                                    conn.sendall(reply)
                                    print("  S: 221 2.0.0 Bye")
                                    break
                                else:
                                    reply = b"250 OK\r\n"
                                conn.sendall(reply)
                                print(f"  S: {reply.decode().strip().replace(chr(13)+chr(10), ' / ')}")
                                if data_mode:
                                    if buf:
                                        data_chunks.append(buf)
                                        buf = b""
                                    break
                            if not data_mode and upper == "QUIT":
                                break
                if once:
                    break
        except KeyboardInterrupt:
            print("\n[SMTP-сервер] Остановлен пользователем.")


if __name__ == "__main__":
    main()
