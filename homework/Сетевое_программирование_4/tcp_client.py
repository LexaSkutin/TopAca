import socket
import time

def tcp_client():
    host = '127.0.0.1'
    port = 5000
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))
        
        # Отправка файла
        start_time = time.time()
        with open('test_file.txt', 'rb') as f:
            while True:
                data = f.read(1024)
                if not data:
                    break
                s.sendall(data)
        
        # Отправка сообщения
        message = "This is a test message via TCP"
        s.sendall(message.encode())
        
        print(f"TCP transfer completed in {time.time() - start_time:.2f} seconds")

if __name__ == '__main__':
    tcp_client()