"""Асинхронный TCP-сервер (asyncio) с одновременной обработкой клиентов и защитой от обрыва связи."""

from __future__ import annotations

import asyncio
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9095

active_clients: set[str] = set()


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Асинхронно обслуживает одного клиента без блокировки основного цикла событий."""
    addr = writer.get_extra_info("peername")
    client_id = f"{addr[0]}:{addr[1]}" if addr else "unknown"
    active_clients.add(client_id)
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [Сервер] Подключился клиент {client_id} | Активных: {len(active_clients)}", flush=True)

    try:
        writer.write(f"Добро пожаловать на асинхронный сервер! Ваш адрес: {client_id}\n".encode("utf-8"))
        await writer.drain()

        while True:
            data = await reader.readline()
            if not data:
                # Штатное закрытие соединения клиентом (EOF)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] [Сервер] Клиент {client_id} закрыл соединение.", flush=True)
                break

            message = data.decode("utf-8", errors="replace").strip()
            if not message:
                continue

            print(f"[{datetime.now().strftime('%H:%M:%S')}] [От {client_id}] {message}", flush=True)

            if message.lower() in ("/exit", "exit", "quit"):
                writer.write("До свидания! Соединение закрывается.\n".encode("utf-8"))
                await writer.drain()
                break

            # Имитация неблокирующей асинхронной обработки (не тормозит других клиентов)
            await asyncio.sleep(0.1)
            reply = f"[Эхо от сервера | онлайн={len(active_clients)}] Принято: {message}\n"
            writer.write(reply.encode("utf-8"))
            await writer.drain()

    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, asyncio.IncompleteReadError):
        # Аварийный разрыв соединения (клиент закрыт принудительно) — сервер продолжает работу
        print(f"[{datetime.now().strftime('%H:%M:%S')}] [Сервер] Клиент {client_id} оборвал связь (обработано без падения).", flush=True)
    finally:
        active_clients.discard(client_id)
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
        print(f"[{datetime.now().strftime('%H:%M:%S')}] [Сервер] Отключён {client_id} | Осталось активных: {len(active_clients)}", flush=True)


async def main() -> None:
    server = await asyncio.start_server(handle_client, HOST, PORT)
    print(f"[Асинхронный сервер] Запущен на {HOST}:{PORT} (Ctrl+C для остановки)...", flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Асинхронный сервер] Работа корректно остановлена.")
