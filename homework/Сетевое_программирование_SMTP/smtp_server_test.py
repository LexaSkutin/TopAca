"""Локальный тестовый SMTP-сервер на сокетах для проверки отправки писем."""

import socket

HOST = "127.0.0.1"
PORT = 1025


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"[SMTP-сервер] Ожидание соединения на {HOST}:{PORT}...")
        conn, addr = srv.accept()
        with conn:
            conn.sendall(b"220 localhost SimpleSMTP ready\r\n")
            data_mode = False
            received_bytes = 0
            buf = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                buf += chunk
                if data_mode:
                    received_bytes += len(chunk)
                    if b"\r\n.\r\n" in buf:
                        conn.sendall(b"250 OK message queued\r\n")
                        data_mode = False
                        buf = b""
                else:
                    line = buf.decode("utf-8", errors="replace").strip()
                    buf = b""
                    upper = line.upper()
                    if upper.startswith(("EHLO", "HELO")):
                        conn.sendall(b"250-localhost\r\n250 OK\r\n")
                    elif upper.startswith("MAIL FROM:") or upper.startswith("RCPT TO:"):
                        conn.sendall(b"250 OK\r\n")
                    elif upper == "DATA":
                        conn.sendall(b"354 End data with <CR><LF>.<CR><LF>\r\n")
                        data_mode = True
                    elif upper == "QUIT":
                        conn.sendall(b"221 Bye\r\n")
                        break
                    else:
                        conn.sendall(b"250 OK\r\n")
            print(f"[SMTP-сервер] Письмо от {addr[0]} принято ({received_bytes} байт).")


if __name__ == "__main__":
    main()
