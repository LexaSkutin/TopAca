import asyncio
import websockets

async def handle_client(websocket, path):
    async for message in websocket:
        print(f"Получено сообщение: {message}")
        await websocket.send(f"Сообщение получено: {message}")

start_server = websockets.serve(handle_client, "localhost", 8080)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()