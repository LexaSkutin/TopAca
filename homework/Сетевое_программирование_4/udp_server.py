import socket
import time

def udp_server():
    host = '127.0.0.1'
    port = 5001
    
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((host, port))
        print(f"UDP Server listening on {host}:{port}")
        
        # Получение файла
        start_time = time.time()
        with open('received_file_udp.txt', 'wb') as f:
            while True:
                data, addr = s.recvfrom(1024)
                if data == b'END':
                    break
                f.write(data)
                s.sendto(b'ACK', addr)
        file_time = time.time() - start_time
        
        # Получение сообщения
        message, addr = s.recvfrom(1024)
        message_time = time.time() - start_time - file_time
        
        print(f"UDP file transfer completed in {file_time:.2f} seconds")
        print(f"UDP message transfer completed in {message_time:.2f} seconds")

if __name__ == '__main__':
    udp_server()