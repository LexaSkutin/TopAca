import asyncio

async def tcp_echo_client():
    reader, writer = await asyncio.open_connection('127.0.0.1', 8888)
    
    try:
        while True:
            message = input("Введите сообщение (или 'exit' для выхода): ")
            if message.lower() == 'exit':
                break
                
            writer.write(message.encode())
            await writer.drain()
            
            data = await reader.read(1024)
            print(f"Ответ сервера: {data.decode()}")
            
    finally:
        writer.close()
        await writer.wait_closed()

if __name__ == '__main__':
    asyncio.run(tcp_echo_client())