"""Multicast-сервер для постоянной периодической рассылки уведомлений в группу."""

from __future__ import annotations

import argparse
import socket
import struct
import time
from datetime import datetime

MCAST_GRP = "224.1.1.1"
MCAST_PORT = 5007

PERIODIC_MESSAGES = [
    "Сервер обновлен: версия 2.4 (статус: активен)",
    "Доступен новый пакет конфигурации для узлов группы",
    "Плановая проверка связи (heartbeat): потерь нет",
    "Синхронизация кэша и параметров сети выполнена",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Multicast-сервер постоянной рассылки")
    parser.add_argument("--interval", type=float, default=2.0, help="Интервал между сообщениями (сек)")
    parser.add_argument("--count", type=int, default=0, help="Число итераций (0 = бесконечная рассылка)")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    # TTL = 1 ограничивает рассылку пределами локального сегмента сети
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack("b", 1))
    # Разрешаем локальным клиентам на этой же машине получать пакеты
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)

    print(f"[Multicast-сервер] Постоянная рассылка в группу {MCAST_GRP}:{MCAST_PORT} (интервал {args.interval} с)")
    print("[Multicast-сервер] Для остановки нажмите Ctrl+C.\n")

    seq = 0
    try:
        while args.count == 0 or seq < args.count:
            seq += 1
            now_str = datetime.now().strftime("%H:%M:%S")
            body = PERIODIC_MESSAGES[(seq - 1) % len(PERIODIC_MESSAGES)]
            packet_text = f"[Сервер | #{seq:02d} | {now_str}] {body}"
            sock.sendto(packet_text.encode("utf-8"), (MCAST_GRP, MCAST_PORT))
            print(f"[Отправлено] {packet_text}", flush=True)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[Multicast-сервер] Рассылка остановлена оператором.")
    finally:
        sock.close()


if __name__ == "__main__":
    main()
