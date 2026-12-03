import asyncio

async def handle_client(reader, writer):
    addr = writer.get_extra_info('peername')
    print(f"Клиент {addr} подключен")
    
    try:
        while True:
            data = await reader.read(1024)
            if not data:
                break
                
            message = data.decode().strip()
            print(f"Клиент {addr}: {message}")
            
            response = f"Сервер отвечает клиенту {addr}: {message.upper()}"
            writer.write(response.encode())
            await writer.drain()
            
    except ConnectionError:
        print(f"Клиент {addr} отключился с ошибкой")
    finally:
        writer.close()
        await writer.wait_closed()
        print(f"Клиент {addr} отключился")

async def main():
    server = await asyncio.start_server(
        handle_client, '127.0.0.1', 8888)
    
    addr = server.sockets[0].getsockname()
    print(f'Сервер запущен на {addr[0]}:{addr[1]}')
    print('Ожидание подключений...')
    
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Сервер остановлен")