"""Простой HTTP-сервер на чистых сокетах (порт 8080)."""

import socket

HOST = "127.0.0.1"
PORT = 8080

HTML_BODY = """<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><title>Тест HTTP</title></head>
<body><h1>Привет, мир!</h1><p>Ответ от сокетного HTTP-сервера.</p></body>
</html>"""


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"[HTTP-сервер] Слушаю http://{HOST}:{PORT}/")

        conn, addr = srv.accept()
        with conn:
            request = conn.recv(4096).decode("utf-8", errors="replace")
            first_line = request.splitlines()[0] if request else ""
            print(f"[HTTP-сервер] Запрос от {addr[0]}:{addr[1]} -> {first_line}")

            body_bytes = HTML_BODY.encode("utf-8")
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body_bytes)}\r\n"
                "Connection: close\r\n\r\n"
            ).encode("utf-8") + body_bytes

            conn.sendall(response)
            print("[HTTP-сервер] Отправлена статическая HTML-страница (200 OK).")


if __name__ == "__main__":
    main()
