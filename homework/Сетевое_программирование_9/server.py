import asyncio
import websockets

async def handle_connection(websocket, path):
    async for message in websocket:
        print(f"Сообщение от клиента: {message}")
        await websocket.send(f"Ответ сервера: {message}")

async def main():
    async with websockets.serve(handle_connection, "localhost", 8080):
        print("Сервер запущен на порту 8080")
        await asyncio.Future()  # Бесконечный цикл

asyncio.run(main())