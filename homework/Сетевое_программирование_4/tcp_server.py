import socket
import time

def tcp_server():
    host = '127.0.0.1'
    port = 5000
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen(1)
        print(f"TCP Server listening on {host}:{port}")
        
        conn, addr = s.accept()
        print(f"TCP connection from {addr}")
        
        # Получение файла
        start_time = time.time()
        with open('received_file_tcp.txt', 'wb') as f:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                f.write(data)
        file_time = time.time() - start_time
        
        # Получение сообщения
        message = conn.recv(1024).decode()
        message_time = time.time() - start_time - file_time
        
        print(f"TCP file transfer completed in {file_time:.2f} seconds")
        print(f"TCP message transfer completed in {message_time:.2f} seconds")
        
        conn.close()

if __name__ == '__main__':
    tcp_server()