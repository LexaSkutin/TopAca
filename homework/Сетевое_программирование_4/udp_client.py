import socket
import time

def udp_client():
    host = '127.0.0.1'
    port = 5001
    
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        # Отправка файла
        start_time = time.time()
        with open('test_file.txt', 'rb') as f:
            while True:
                data = f.read(1024)
                if not data:
                    s.sendto(b'END', (host, port))
                    break
                s.sendto(data, (host, port))
                s.recvfrom(1024)  # Ожидание подтверждения
        
        # Отправка сообщения
        message = "This is a test message via UDP"
        s.sendto(message.encode(), (host, port))
        
        print(f"UDP transfer completed in {time.time() - start_time:.2f} seconds")

if __name__ == '__main__':
    udp_client()