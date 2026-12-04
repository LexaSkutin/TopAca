"""Multicast-клиент для подписки на группу и приёма сообщений."""

import socket
import struct
import sys

MCAST_GRP = "224.1.1.1"
MCAST_PORT = 5007


def main() -> None:
    client_name = sys.argv[1] if len(sys.argv) > 1 else "Клиент-1"
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", MCAST_PORT))
    sock.settimeout(5.0)

    mreq = struct.pack("4sl", socket.inet_aton(MCAST_GRP), socket.INADDR_ANY)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
    print(f"[{client_name}] Подписан на {MCAST_GRP}:{MCAST_PORT}")

    while True:
        data, addr = sock.recvfrom(1024)
        text = data.decode("utf-8")
        if text == "__END__":
            break
        print(f"[{client_name}] Получено от {addr[0]}: {text}")

    sock.close()
    print(f"[{client_name}] Завершил работу.")


if __name__ == "__main__":
    main()
