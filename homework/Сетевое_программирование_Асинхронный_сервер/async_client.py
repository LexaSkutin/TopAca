"""Асинхронный клиент для проверки одновременной работы и обработки отключения."""

from __future__ import annotations

import asyncio
import sys

HOST = "127.0.0.1"
PORT = 9095


async def run_client(name: str, auto_crash: bool = False) -> None:
    reader, writer = await asyncio.open_connection(HOST, PORT)
    welcome = (await reader.readline()).decode("utf-8", errors="replace").strip()
    print(f"[{name}] {welcome}", flush=True)

    if auto_crash:
        # Демонстрация отправки сообщения и резкого обрыва сокета (имитация падения клиента)
        writer.write(f"Привет от {name}! Сейчас сымитирую резкий обрыв.\n".encode("utf-8"))
        await writer.drain()
        resp = (await reader.readline()).decode("utf-8", errors="replace").strip()
        print(f"[{name}] Ответ: {resp}", flush=True)
        writer.close()
        print(f"[{name}] Соединение резко разорвано.", flush=True)
        return

    print(f"[{name}] Вводите сообщения (или /exit для выхода):", flush=True)
    loop = asyncio.get_running_loop()
    try:
        while True:
            text = await loop.run_in_executor(None, input)
            clean = text.strip()
            if not clean:
                continue
            writer.write((clean + "\n").encode("utf-8"))
            await writer.drain()
            reply = (await reader.readline()).decode("utf-8", errors="replace").strip()
            print(f"[{name}] {reply}", flush=True)
            if clean.lower() in ("/exit", "exit", "quit"):
                break
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        print(f"[{name}] Отключился.", flush=True)


if __name__ == "__main__":
    client_name = sys.argv[1] if len(sys.argv) > 1 else "Клиент-1"
    crash_mode = "--crash" in sys.argv
    asyncio.run(run_client(client_name, auto_crash=crash_mode))
