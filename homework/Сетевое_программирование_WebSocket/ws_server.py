"""Консольный WebSocket-сервер (RFC 6455) на стандартных модулях Python."""

import base64
import hashlib
import socket
import struct
import threading

HOST = "127.0.0.1"
PORT = 8765
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

clients: list[socket.socket] = []
clients_lock = threading.Lock()


def ws_encode_frame(text: str) -> bytes:
    payload = text.encode("utf-8")
    length = len(payload)
    if length < 126:
        header = struct.pack("!BB", 0x81, length)
    else:
        header = struct.pack("!BBH", 0x81, 126, length)
    return header + payload


def ws_decode_frame(conn: socket.socket) -> str | None:
    head = conn.recv(2)
    if len(head) < 2:
        return None
    b1, b2 = head[0], head[1]
    if (b1 & 0x0F) == 0x8:  # Close frame
        return None
    masked = bool(b2 & 0x80)
    length = b2 & 0x7F
    if length == 126:
        length = struct.unpack("!H", conn.recv(2))[0]
    mask_key = conn.recv(4) if masked else b""
    payload = bytearray(conn.recv(length))
    if masked:
        for i in range(length):
            payload[i] ^= mask_key[i % 4]
    return payload.decode("utf-8", errors="replace")


def broadcast(message: str, sender: socket.socket) -> None:
    frame = ws_encode_frame(message)
    with clients_lock:
        for c in list(clients):
            if c is not sender:
                try:
                    c.sendall(frame)
                except OSError:
                    pass


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    try:
        req = conn.recv(2048).decode("utf-8", errors="replace")
        key = ""
        for line in req.splitlines():
            if line.lower().startswith("sec-websocket-key:"):
                key = line.split(":", 1)[1].strip()
                break
        accept = base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()
        handshake = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
        )
        conn.sendall(handshake.encode("utf-8"))
        print(f"[WS-сервер] Клиент {addr[0]}:{addr[1]} прошёл WebSocket handshake")

        with clients_lock:
            clients.append(conn)

        while True:
            msg = ws_decode_frame(conn)
            if msg is None:
                break
            print(f"[WS-сервер] Сообщение: {msg}")
            broadcast(msg, conn)
    finally:
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        srv.settimeout(4.0)
        print(f"[WS-сервер] Чат запущен на ws://{HOST}:{PORT}")
        threads = []
        for _ in range(2):
            try:
                conn, addr = srv.accept()
                t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
                t.start()
                threads.append(t)
            except TimeoutError:
                break
        for t in threads:
            t.join(timeout=3.0)
        print("[WS-сервер] Сессия демонстрации завершена.")


if __name__ == "__main__":
    main()
