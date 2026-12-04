"""HTTP-сервер на чистых TCP-сокетах (порт 8080), отдающий статическую HTML-страницу."""

from __future__ import annotations

import socket
import sys
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8080

INDEX_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Сетевое программирование — HTTP-сервер</title>
  <style>
    body { font-family: 'Segoe UI', Arial, sans-serif; background: #f4f6f9; color: #222; margin: 40px; }
    .card { max-width: 680px; margin: auto; background: #fff; padding: 28px 34px; border-radius: 10px; box-shadow: 0 4px 14px rgba(0,0,0,0.08); }
    h1 { color: #1b5e20; margin-top: 0; }
    .meta { margin-top: 18px; padding: 12px 16px; background: #eef5ee; border-left: 4px solid #2e7d32; font-size: 14px; }
    code { background: #eee; padding: 2px 6px; border-radius: 4px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Привет, мир!</h1>
    <p>Эта статическая HTML-страница отдаётся простейшим HTTP-сервером, написанным на чистых TCP-сокетах Python (<code>socket</code>) на порту <b>8080</b>.</p>
    <div class="meta">
      <b>Студент:</b> Карпенко Владислав<br>
      <b>Предмет:</b> Сетевое программирование (Задание №6 — Работа с HTTP)<br>
      <b>Протокол:</b> HTTP/1.1 &middot; <code>200 OK</code>
    </div>
  </div>
</body>
</html>"""

NOT_FOUND_HTML = """<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><title>404 — Не найдено</title></head>
<body><h1>404 Not Found</h1><p>Запрошенный ресурс на сервере отсутствует.</p></body>
</html>"""


def build_response(status_line: str, body: str) -> bytes:
    """Формирует корректный HTTP/1.1 ответ со всеми обязательными заголовками."""
    body_bytes = body.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status_line}\r\n"
        "Server: RawSocketHTTP/1.0 (Python)\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return headers.encode("utf-8") + body_bytes


def main() -> None:
    max_requests = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
    served = 0

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(10)
        srv.settimeout(1.0)
        print(f"[HTTP-сервер] Запущен на http://{HOST}:{PORT}/ (Ctrl+C для остановки)")

        try:
            while max_requests == 0 or served < max_requests:
                try:
                    conn, addr = srv.accept()
                except TimeoutError:
                    continue
                with conn:
                    raw_req = conn.recv(4096).decode("utf-8", errors="replace")
                    if not raw_req.strip():
                        continue
                    lines = raw_req.splitlines()
                    req_line = lines[0]
                    parts = req_line.split()
                    method = parts[0] if len(parts) > 0 else "GET"
                    path = parts[1] if len(parts) > 1 else "/"

                    ua = ""
                    for ln in lines[1:]:
                        if ln.lower().startswith("user-agent:"):
                            ua = ln.split(":", 1)[1].strip()
                            break

                    if method == "GET" and path in ("/", "/index.html"):
                        status = "200 OK"
                        payload = build_response(status, INDEX_HTML)
                    else:
                        status = "404 Not Found"
                        payload = build_response(status, NOT_FOUND_HTML)

                    conn.sendall(payload)
                    served += 1
                    ts = datetime.now().strftime("%H:%M:%S")
                    print(
                        f"[{ts}] {addr[0]}:{addr[1]} \"{req_line}\" -> {status} "
                        f"({len(payload)} байт) | UA: {ua or '-'}"
                    )
        except KeyboardInterrupt:
            print("\n[HTTP-сервер] Остановлен пользователем.")


if __name__ == "__main__":
    main()
