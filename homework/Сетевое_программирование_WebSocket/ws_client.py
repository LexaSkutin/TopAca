"""Интерактивный консольный WebSocket-клиент (RFC 6455)."""

from __future__ import annotations

import base64
import os
import socket
import struct
import sys
import threading
import time
from urllib.parse import quote

HOST = "127.0.0.1"
PORT = 8765


def send_frame(sock: socket.socket, opcode: int, payload: bytes) -> None:
    """Отправляет замаскированный WebSocket-фрейм (клиент -> сервер)."""
    mask = os.urandom(4)
    length = len(payload)
    if length < 126:
        header = struct.pack("!BB", 0x80 | opcode, 0x80 | length)
    else:
        header = struct.pack("!BBH", 0x80 | opcode, 0x80 | 126, length)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    sock.sendall(header + mask + masked)


def recv_exact(sock: socket.socket, size: int) -> bytes:
    chunks: list[bytes] = []
    got = 0
    while got < size:
        chunk = sock.recv(size - got)
        if not chunk:
            raise ConnectionError("EOF")
        chunks.append(chunk)
        got += len(chunk)
    return b"".join(chunks)


def recv_frame(sock: socket.socket) -> tuple[int, str] | None:
    try:
        head = recv_exact(sock, 2)
        opcode = head[0] & 0x0F
        length = head[1] & 0x7F
        if length == 126:
            length = struct.unpack("!H", recv_exact(sock, 2))[0]
        elif length == 127:
            length = struct.unpack("!Q", recv_exact(sock, 8))[0]
        payload = recv_exact(sock, length)
        return opcode, payload.decode("utf-8", errors="replace")
    except (ConnectionError, OSError):
        return None


def reader_thread(sock: socket.socket, name: str, stop_event: threading.Event) -> None:
    """Постоянно принимает входящие сообщения чата от WebSocket-сервера."""
    while not stop_event.is_set():
        frame = recv_frame(sock)
        if frame is None:
            break
        opcode, text = frame
        if opcode == 0x8:
            break
        if opcode == 0x1:
            print(f"\r[{name}] {text}", flush=True)


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "Алиса"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((HOST, PORT))
        ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /?name={quote(name)} HTTP/1.1\r\n"
            f"Host: {HOST}:{PORT}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("utf-8"))
        handshake_resp = sock.recv(2048).decode("utf-8", errors="replace")
        if "101 Switching Protocols" not in handshake_resp:
            raise RuntimeError(f"Ошибка WebSocket handshake:\n{handshake_resp}")

        print(f"[{name}] Подключён к ws://{HOST}:{PORT}. Введите сообщение (/exit для выхода):")
        stop_event = threading.Event()
        t = threading.Thread(target=reader_thread, args=(sock, name, stop_event), daemon=True)
        t.start()

        try:
            while not stop_event.is_set():
                try:
                    text = input()
                except EOFError:
                    time.sleep(1.0)
                    break
                clean = text.strip()
                if clean.lower() in ("/exit", "/quit"):
                    send_frame(sock, 0x8, b"")
                    break
                if clean:
                    send_frame(sock, 0x1, clean.encode("utf-8"))
        except KeyboardInterrupt:
            try:
                send_frame(sock, 0x8, b"")
            except OSError:
                pass
        finally:
            stop_event.set()
            print(f"[{name}] Отключён от чата.")


if __name__ == "__main__":
    main()
