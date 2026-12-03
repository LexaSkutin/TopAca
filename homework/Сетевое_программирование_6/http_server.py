import socket

# Простая HTML-страница для ответа
HTML_RESPONSE = """HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n\r\n
<!DOCTYPE html>
<html>
<head>
    <title>Simple HTTP Server</title>
</head>
<body>
    <h1>Hello, World!</h1>
    <p>This is a simple HTTP server response.</p>
</body>
</html>
"""

def run_server():
    # Создаем TCP-сокет
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Привязываем сокет к адресу и порту
    server_socket.bind(('localhost', 8080))
    
    # Начинаем слушать входящие соединения
    server_socket.listen(1)
    print("Server started on port 8080")
    
    try:
        while True:
            # Принимаем соединение
            client_socket, client_address = server_socket.accept()
            print(f"Connection from {client_address}")
            
            try:
                # Читаем запрос (первые 1024 байта)
                request = client_socket.recv(1024).decode()
                
                # Логируем метод и путь (первая строка запроса)
                first_line = request.split('\r\n')[0]
                print(f"Request: {first_line}")
                
                # Отправляем HTML-ответ
                client_socket.sendall(HTML_RESPONSE.encode())
                
            except Exception as e:
                print(f"Error: {e}")
            finally:
                client_socket.close()
                
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server_socket.close()

if __name__ == "__main__":
    run_server()