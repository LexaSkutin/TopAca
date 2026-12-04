"""UDP-сервер для приёма сообщений и файла по датаграммам с учётом потерь и порядка."""

from __future__ import annotations

import hashlib
import socket
import struct
import sys
import time

HOST = "127.0.0.1"
PORT = 9092
BUFFER_SIZE = 4096
OUTPUT_FILE = "received_udp.txt"


def main() -> None:
    once = "--once" in sys.argv
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024 * 1024)
        srv.bind((HOST, PORT))
        srv.settimeout(1.0)
        print(f"[UDP-сервер] Слушаю датаграммы на {HOST}:{PORT} (Ctrl+C для остановки)...")

        try:
            while True:
                chunks: dict[int, bytes] = {}
                msg_received = 0
                expected_total = 0
                expected_sha = ""
                client_addr: tuple[str, int] | None = None
                session_start = 0.0
                out_of_order = 0
                last_seq = -1

                while True:
                    try:
                        packet, addr = srv.recvfrom(BUFFER_SIZE)
                    except TimeoutError:
                        if client_addr is not None:
                            # Клиент перестал слать до прихода EOF (потеря маркера или таймаут хвоста)
                            break
                        continue

                    if client_addr is None:
                        client_addr = addr
                        session_start = time.perf_counter()
                        srv.settimeout(1.5)
                        print(f"[UDP-сервер] Начат приём сессии от {addr[0]}:{addr[1]}")

                    ptype = packet[:4]
                    if ptype == b"MSG|":
                        msg_received += 1
                        _, idx_b, text_b = packet.split(b"|", 2)
                        print(f"[UDP-сервер] Сообщение #{idx_b.decode()}: {text_b.decode('utf-8')}")
                    elif ptype == b"DAT|":
                        seq, total = struct.unpack("!II", packet[4:12])
                        expected_total = total
                        if seq < last_seq:
                            out_of_order += 1
                        last_seq = seq
                        chunks[seq] = packet[12:]
                    elif ptype == b"EOF|":
                        _, total_s, sha_s = packet.decode("utf-8").split("|", 2)
                        expected_total = int(total_s)
                        expected_sha = sha_s
                        break

                if client_addr is None:
                    continue

                elapsed_ms = (time.perf_counter() - session_start) * 1000
                assembled = b"".join(chunks[i] for i in sorted(chunks))
                with open(OUTPUT_FILE, "wb") as f:
                    f.write(assembled)

                actual_sha = hashlib.sha256(assembled).hexdigest()
                integrity_ok = bool(expected_sha) and (actual_sha == expected_sha)
                lost = max(0, expected_total - len(chunks))
                loss_pct = (lost / expected_total * 100.0) if expected_total else 0.0

                status = "OK" if (integrity_ok and lost == 0) else "PARTIAL"
                reply = f"{status}|{len(chunks)}|{expected_total}|{len(assembled)}|{elapsed_ms:.3f}"
                srv.sendto(reply.encode("utf-8"), client_addr)

                print(
                    f"[UDP-сервер] Файл '{OUTPUT_FILE}' ({len(assembled)} байт) | "
                    f"Пакетов: {len(chunks)}/{expected_total} (потерь: {lost}, {loss_pct:.1f}%, "
                    f"не по порядку: {out_of_order}) | SHA-256: {'совпал' if integrity_ok else 'ошибка'} | "
                    f"Время: {elapsed_ms:.3f} мс"
                )

                srv.settimeout(1.0)
                if once:
                    break
        except KeyboardInterrupt:
            print("\n[UDP-сервер] Работа остановлена пользователем.")


if __name__ == "__main__":
    main()
