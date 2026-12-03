import socket

def http_client(host, path='/'):
    try:
        # Создаем TCP-сокет
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Устанавливаем соединение с сервером на 80 порту
        client_socket.connect((host, 80))
        
        # Формируем HTTP GET-запрос
        request = f"GET {path} HTTP/1.1\r\n" \
                 f"Host: {host}\r\n" \
                 f"Connection: close\r\n\r\n"
        
        # Отправляем запрос
        client_socket.send(request.encode())
        
        # Получаем и выводим ответ
        response = b''
        while True:
            part = client_socket.recv(4096)
            if not part:
                break
            response += part
        
        # Разделяем заголовки и тело ответа
        headers, _, body = response.partition(b'\r\n\r\n')
        
        print("Headers:")
        print(headers.decode())
        print("\nBody:")
        print(body.decode())
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()

if __name__ == "__main__":
    http_client("example.com")