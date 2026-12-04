"""Multicast-клиент: постоянное прослушивание группы и участие в групповом чате."""

from __future__ import annotations

import socket
import struct
import sys
import threading
import time
from datetime import datetime

MCAST_GRP = "224.1.1.1"
MCAST_PORT = 5007


def create_multicast_receiver() -> socket.socket:
    """Создаёт UDP-сокет и подписывает его на multicast-группу 224.1.1.1:5007."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", MCAST_PORT))
    # БЕЗ короткого таймаута: клиент работает постоянно и не вылетает с TimeoutError
    mreq = struct.pack("4sl", socket.inet_aton(MCAST_GRP), socket.INADDR_ANY)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
    return sock


def receiver_loop(sock: socket.socket, client_name: str, stop_event: threading.Event) -> None:
    """Непрерывно принимает все multicast-сообщения от сервера и участников чата."""
    sock.settimeout(0.5)
    while not stop_event.is_set():
        try:
            data, addr = sock.recvfrom(4096)
        except TimeoutError:
            continue
        except OSError:
            break
        text = data.decode("utf-8", errors="replace")
        print(f"[{client_name} <- {addr[0]}] {text}", flush=True)


def main() -> None:
    client_name = sys.argv[1] if len(sys.argv) > 1 else "Клиент-1"
    recv_sock = create_multicast_receiver()

    send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    send_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack("b", 1))
    send_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)

    stop_event = threading.Event()
    listener = threading.Thread(
        target=receiver_loop, args=(recv_sock, client_name, stop_event), daemon=True
    )
    listener.start()

    print(f"[{client_name}] Подписан на группу {MCAST_GRP}:{MCAST_PORT} (постоянный приём)")
    print(f"[{client_name}] Введите текст для отправки в групповой чат (или /exit для выхода):")

    join_msg = f"[Чат | {datetime.now().strftime('%H:%M:%S')}] {client_name} присоединился к группе"
    send_sock.sendto(join_msg.encode("utf-8"), (MCAST_GRP, MCAST_PORT))

    try:
        while True:
            try:
                user_text = input()
            except EOFError:
                # Если запущено без интерактивного ввода — просто слушаем бесконечно
                while not stop_event.is_set():
                    time.sleep(0.5)
                break
            clean = user_text.strip()
            if clean.lower() in ("/exit", "/quit"):
                break
            if clean:
                chat_packet = f"[Чат | {datetime.now().strftime('%H:%M:%S')}] {client_name}: {clean}"
                send_sock.sendto(chat_packet.encode("utf-8"), (MCAST_GRP, MCAST_PORT))
    except KeyboardInterrupt:
        print(f"\n[{client_name}] Выход по Ctrl+C.")
    finally:
        stop_event.set()
        recv_sock.close()
        send_sock.close()
        print(f"[{client_name}] Отключён от группы.")


if __name__ == "__main__":
    main()
