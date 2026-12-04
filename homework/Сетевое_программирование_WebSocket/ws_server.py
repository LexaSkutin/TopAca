"""Многопользовательский WebSocket-сервер (RFC 6455) на чистых сокетах и потоках."""

from __future__ import annotations

import base64
import hashlib
import socket
import struct
import threading
from datetime import datetime
from urllib.parse import parse_qs, unquote, urlparse

HOST = "127.0.0.1"
PORT = 8765
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

clients: dict[socket.socket, str] = {}
clients_lock = threading.Lock()


def encode_frame(opcode: int, payload: bytes) -> bytes:
    """Кодирует WebSocket-фрейм (сервер -> клиент без маскирования)."""
    length = len(payload)
    if length < 126:
        header = struct.pack("!BB", 0x80 | opcode, length)
    elif length < 65536:
        header = struct.pack("!BBH", 0x80 | opcode, 126, length)
    else:
        header = struct.pack("!BBQ", 0x80 | opcode, 127, length)
    return header + payload


def recv_exact(conn: socket.socket, size: int) -> bytes:
    """Читает ровно size байт из сокета."""
    chunks: list[bytes] = []
    got = 0
    while got < size:
        chunk = conn.recv(size - got)
        if not chunk:
            raise ConnectionError("EOF")
        chunks.append(chunk)
        got += len(chunk)
    return b"".join(chunks)


def decode_frame(conn: socket.socket) -> tuple[int, bytes] | None:
    """Декодирует один входящий WebSocket-фрейм RFC 6455."""
    try:
        head = recv_exact(conn, 2)
    except ConnectionError:
        return None
    b1, b2 = head[0], head[1]
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    length = b2 & 0x7F

    try:
        if length == 126:
            length = struct.unpack("!H", recv_exact(conn, 2))[0]
        elif length == 127:
            length = struct.unpack("!Q", recv_exact(conn, 8))[0]
        mask_key = recv_exact(conn, 4) if masked else b""
        payload = bytearray(recv_exact(conn, length))
    except ConnectionError:
        return None

    if masked:
        for i in range(length):
            payload[i] ^= mask_key[i % 4]
    return opcode, bytes(payload)


def broadcast(text: str, exclude: socket.socket | None = None) -> None:
    """Рассылает текстовое сообщение всем активным клиентам чата."""
    frame = encode_frame(0x1, text.encode("utf-8"))
    with clients_lock:
        targets = [c for c in clients if c is not exclude]
    for c in targets:
        try:
            c.sendall(frame)
        except OSError:
            pass


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    """Выполняет WebSocket handshake и обслуживает обмен сообщениями одного клиента."""
    username = f"Гость-{addr[1]}"
    try:
        req = conn.recv(4096).decode("utf-8", errors="replace")
        if not req:
            return
        lines = req.splitlines()
        req_target = lines[0].split()[1] if lines and len(lines[0].split()) > 1 else "/"
        parsed = urlparse(req_target)
        query_name = parse_qs(parsed.query).get("name", [""])[0].strip()
        if query_name:
            username = unquote(query_name)

        ws_key = ""
        for line in lines[1:]:
            lower = line.lower()
            if lower.startswith("sec-websocket-key:"):
                ws_key = line.split(":", 1)[1].strip()
            elif lower.startswith("x-chat-user:") and not query_name:
                username = unquote(line.split(":", 1)[1].strip()) or username

        if not ws_key:
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return

        accept = base64.b64encode(hashlib.sha1((ws_key + WS_GUID).encode("utf-8")).digest()).decode("ascii")
        handshake = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
        )
        conn.sendall(handshake.encode("utf-8"))

        with clients_lock:
            clients[conn] = username
            online = len(clients)

        ts = datetime.now().strftime("%H:%M:%S")
        join_notice = f"[{ts}] [Система] {username} вошёл в чат (онлайн: {online})"
        print(f"[WS-сервер] {addr[0]}:{addr[1]} handshake OK -> {join_notice}", flush=True)
        broadcast(join_notice)

        while True:
            frame = decode_frame(conn)
            if frame is None:
                break
            opcode, payload = frame
            if opcode == 0x8:  # Close
                try:
                    conn.sendall(encode_frame(0x8, b""))
                except OSError:
                    pass
                break
            if opcode == 0x9:  # Ping -> Pong
                try:
                    conn.sendall(encode_frame(0xA, payload))
                except OSError:
                    break
                continue
            if opcode == 0x1:  # Text
                text = payload.decode("utf-8", errors="replace").strip()
                if not text:
                    continue
                msg_line = f"[{datetime.now().strftime('%H:%M:%S')}] {username}: {text}"
                print(f"[WS-сервер] {msg_line}", flush=True)
                broadcast(msg_line)
    finally:
        removed_name = username
        with clients_lock:
            if conn in clients:
                removed_name = clients.pop(conn)
                online = len(clients)
            else:
                online = len(clients)
        try:
            conn.close()
        except OSError:
            pass
        leave_notice = f"[{datetime.now().strftime('%H:%M:%S')}] [Система] {removed_name} покинул чат (онлайн: {online})"
        print(f"[WS-сервер] {leave_notice}", flush=True)
        broadcast(leave_notice)


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(20)
        srv.settimeout(1.0)
        print(f"[WS-сервер] WebSocket-чат запущен на ws://{HOST}:{PORT} (Ctrl+C для остановки)", flush=True)

        try:
            while True:
                try:
                    conn, addr = srv.accept()
                except TimeoutError:
                    continue
                t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
                t.start()
        except KeyboardInterrupt:
            print("\n[WS-сервер] Сервер остановлен.")


if __name__ == "__main__":
    main()
