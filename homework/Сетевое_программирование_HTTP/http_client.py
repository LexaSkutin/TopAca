"""HTTP-клиент на чистых сокетах (без requests)."""

import socket

HOST = "127.0.0.1"
PORT = 8080


def main() -> None:
    request = (
        f"GET / HTTP/1.1\r\n"
        f"Host: {HOST}:{PORT}\r\n"
        "User-Agent: SocketHTTPClient/1.0\r\n"
        "Connection: close\r\n\r\n"
    )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((HOST, PORT))
        sock.sendall(request.encode("utf-8"))

        chunks = []
        while True:
            data = sock.recv(4096)
            if not data:
                break
            chunks.append(data)

    raw_response = b"".join(chunks).decode("utf-8", errors="replace")
    headers, _, body = raw_response.partition("\r\n\r\n")
    print("=== ЗАГОЛОВКИ ОТВЕТА ===")
    print(headers)
    print("=== ТЕЛО (HTML) ===")
    print(body)


if __name__ == "__main__":
    main()
