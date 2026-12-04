"""HTTP-клиент на чистых TCP-сокетах (без requests и urllib)."""

from __future__ import annotations

import socket
import sys


def http_get_raw(host: str, port: int = 80, path: str = "/") -> tuple[str, str]:
    """Выполняет HTTP GET-запрос через сокет и возвращает (заголовки, тело HTML)."""
    request_text = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}:{port}" if port not in (80, 443) else f"GET {path} HTTP/1.1\r\nHost: {host}"
    )
    if port not in (80, 443):
        request_text += (
            "\r\nUser-Agent: RawSocketHTTPClient/1.0\r\n"
            "Accept: text/html,application/xhtml+xml\r\n"
            "Connection: close\r\n\r\n"
        )
    else:
        request_text += (
            "\r\nUser-Agent: RawSocketHTTPClient/1.0\r\n"
            "Accept: text/html,application/xhtml+xml\r\n"
            "Connection: close\r\n\r\n"
        )

    print(f"[HTTP-клиент] Подключение к {host}:{port} (путь: {path})...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(10.0)
        sock.connect((host, port))
        sock.sendall(request_text.encode("utf-8"))

        chunks: list[bytes] = []
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)

    raw_response = b"".join(chunks)
    header_bytes, _, body_bytes = raw_response.partition(b"\r\n\r\n")
    headers = header_bytes.decode("utf-8", errors="replace").replace("\r\n", "\n")

    if "transfer-encoding: chunked" in headers.lower():
        decoded = bytearray()
        pos = 0
        while pos < len(body_bytes):
            line_end = body_bytes.find(b"\r\n", pos)
            if line_end == -1:
                break
            size_hex = body_bytes[pos:line_end].split(b";", 1)[0].strip()
            if not size_hex:
                pos = line_end + 2
                continue
            chunk_len = int(size_hex, 16)
            if chunk_len == 0:
                break
            start = line_end + 2
            decoded.extend(body_bytes[start : start + chunk_len])
            pos = start + chunk_len + 2
        body_bytes = bytes(decoded)

    body = body_bytes.decode("utf-8", errors="replace")
    return headers, body


def main() -> None:
    if len(sys.argv) >= 2:
        host = sys.argv[1]
        port = int(sys.argv[2]) if len(sys.argv) >= 3 else 80
        path = sys.argv[3] if len(sys.argv) >= 4 else "/"
        targets = [(host, port, path)]
    else:
        targets = [
            ("127.0.0.1", 8080, "/"),
            ("example.com", 80, "/"),
        ]

    for host, port, path in targets:
        print("=" * 65)
        try:
            headers, body = http_get_raw(host, port, path)
            print("--- ЗАГОЛОВКИ ОТВЕТА ---")
            print(headers)
            print("--- ТЕЛО ОТВЕТА (HTML) ---")
            print(body.strip())
        except Exception as exc:
            print(f"[Ошибка запроса к {host}:{port}{path}] {exc}")


if __name__ == "__main__":
    main()
