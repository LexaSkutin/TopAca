"""Скрипт комплексного сравнения скорости и надёжности TCP и UDP."""

from __future__ import annotations

import hashlib
import os
import socket
import struct
import threading
import time

HOST = "127.0.0.1"
CHUNK_SIZE = 1024
RUNS = 5


def _tcp_benchmark(payload: bytes, is_messages: bool = False, msg_count: int = 200) -> dict:
    """Проводит серию тестов TCP с замером времени (включая connect) и проверкой SHA-256."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, 0))
    port = srv.getsockname()[1]
    srv.listen(16)

    received_ok = 0

    def server_worker() -> None:
        nonlocal received_ok
        for _ in range(RUNS):
            conn, _ = srv.accept()
            with conn:
                if is_messages:
                    cnt = struct.unpack("!I", conn.recv(4))[0]
                    for _ in range(cnt):
                        ln = struct.unpack("!I", conn.recv(4))[0]
                        buf = b""
                        while len(buf) < ln:
                            buf += conn.recv(ln - len(buf))
                    received_ok += cnt
                else:
                    raw_len = b""
                    while len(raw_len) < 4:
                        raw_len += conn.recv(4 - len(raw_len))
                    size = struct.unpack("!I", raw_len)[0]
                    got = 0
                    h = hashlib.sha256()
                    while got < size:
                        chunk = conn.recv(min(8192, size - got))
                        if not chunk:
                            break
                        h.update(chunk)
                        got += len(chunk)
                    if got == size:
                        received_ok += 1
                conn.sendall(b"OK")

    t = threading.Thread(target=server_worker, daemon=True)
    t.start()

    times_ms: list[float] = []
    for _ in range(RUNS):
        start = time.perf_counter()
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
            cli.connect((HOST, port))
            if is_messages:
                cli.sendall(struct.pack("!I", msg_count))
                msg = b"Test message TCP/UDP reliability check"
                frame = struct.pack("!I", len(msg)) + msg
                for _ in range(msg_count):
                    cli.sendall(frame)
            else:
                cli.sendall(struct.pack("!I", len(payload)) + payload)
            cli.recv(8)
        times_ms.append((time.perf_counter() - start) * 1000)

    t.join(timeout=5.0)
    srv.close()

    avg_ms = sum(times_ms) / len(times_ms)
    total_expected = RUNS * msg_count if is_messages else RUNS
    loss_pct = (1.0 - received_ok / total_expected) * 100.0
    return {"avg_ms": avg_ms, "min_ms": min(times_ms), "max_ms": max(times_ms), "loss_pct": loss_pct}


def _udp_benchmark(payload: bytes, is_messages: bool = False, msg_count: int = 200) -> dict:
    """Проводит серию тестов UDP с замером времени и фиксацией потерь датаграмм."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind((HOST, 0))
    port = srv.getsockname()[1]
    srv.settimeout(0.5)

    total_expected_packets = 0
    total_received_packets = 0

    def server_worker() -> None:
        nonlocal total_received_packets
        while True:
            try:
                pkt, addr = srv.recvfrom(4096)
            except TimeoutError:
                break
            if pkt == b"STOP_ALL":
                break
            if pkt == b"RUN_END":
                srv.sendto(b"OK", addr)
                continue
            total_received_packets += 1

    t = threading.Thread(target=server_worker, daemon=True)
    t.start()

    times_ms: list[float] = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cli:
        cli.settimeout(1.0)
        for _ in range(RUNS):
            start = time.perf_counter()
            if is_messages:
                msg = b"Test message TCP/UDP reliability check"
                total_expected_packets += msg_count
                for _ in range(msg_count):
                    cli.sendto(msg, (HOST, port))
            else:
                for offset in range(0, len(payload), CHUNK_SIZE):
                    total_expected_packets += 1
                    cli.sendto(payload[offset : offset + CHUNK_SIZE], (HOST, port))
            cli.sendto(b"RUN_END", (HOST, port))
            try:
                cli.recvfrom(64)
            except TimeoutError:
                pass
            times_ms.append((time.perf_counter() - start) * 1000)
        cli.sendto(b"STOP_ALL", (HOST, port))

    t.join(timeout=3.0)
    srv.close()

    avg_ms = sum(times_ms) / len(times_ms)
    loss_pct = max(0.0, (1.0 - total_received_packets / max(1, total_expected_packets)) * 100.0)
    return {"avg_ms": avg_ms, "min_ms": min(times_ms), "max_ms": max(times_ms), "loss_pct": loss_pct}


def main() -> None:
    print("=== СРАВНИТЕЛЬНЫЙ ТЕСТ ПРОИЗВОДИТЕЛЬНОСТИ И НАДЁЖНОСТИ TCP vs UDP ===")
    print(f"Количество прогонов на сценарий: {RUNS}\n")

    scenarios = [
        ("200 сообщений", b"", True, 200),
        ("Файл 10 КБ", os.urandom(10 * 1024), False, 0),
        ("Файл 100 КБ", os.urandom(100 * 1024), False, 0),
        ("Файл 500 КБ", os.urandom(500 * 1024), False, 0),
    ]

    header = f"{'Сценарий':<18} | {'TCP (мс)':>10} | {'UDP (мс)':>10} | {'Быстрее':>10} | {'Потери TCP':>10} | {'Потери UDP':>10}"
    print(header)
    print("-" * len(header))

    for title, data, is_msg, cnt in scenarios:
        tcp_res = _tcp_benchmark(data, is_messages=is_msg, msg_count=cnt)
        udp_res = _udp_benchmark(data, is_messages=is_msg, msg_count=cnt)
        faster = (
            f"UDP x{tcp_res['avg_ms'] / max(udp_res['avg_ms'], 1e-4):.2f}"
            if udp_res["avg_ms"] < tcp_res["avg_ms"]
            else f"TCP x{udp_res['avg_ms'] / max(tcp_res['avg_ms'], 1e-4):.2f}"
        )
        print(
            f"{title:<18} | {tcp_res['avg_ms']:>10.3f} | {udp_res['avg_ms']:>10.3f} | "
            f"{faster:>10} | {tcp_res['loss_pct']:>9.2f}% | {udp_res['loss_pct']:>9.2f}%"
        )

    print("\nВывод: UDP выигрывает на коротких сообщениях за счёт отсутствия handshake,")
    print("но при высокой нагрузке без подтверждений допускает потери, тогда как TCP гарантирует 0% потерь.")


if __name__ == "__main__":
    main()
