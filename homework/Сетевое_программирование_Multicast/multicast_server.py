"""Multicast-сервер для периодической рассылки сообщений в группу."""

import socket
import struct
import time

MCAST_GRP = "224.1.1.1"
MCAST_PORT = 5007
MESSAGES = [
    "Сервер обновлен: версия 2.1",
    "Доступен новый пакет конфигурации",
    "Проверка связи с группой клиентов",
]


def main() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    ttl = struct.pack("b", 1)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, ttl)

    print(f"[Multicast-сервер] Рассылка в группу {MCAST_GRP}:{MCAST_PORT}")
    for msg in MESSAGES:
        sock.sendto(msg.encode("utf-8"), (MCAST_GRP, MCAST_PORT))
        print(f"[Multicast-сервер] Отправлено: {msg}")
        time.sleep(0.3)

    sock.sendto(b"__END__", (MCAST_GRP, MCAST_PORT))
    sock.close()
    print("[Multicast-сервер] Рассылка завершена.")


if __name__ == "__main__":
    main()
