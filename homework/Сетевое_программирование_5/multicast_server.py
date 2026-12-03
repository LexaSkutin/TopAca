import socket
import time

MULTICAST_GROUP = '224.1.1.1'
PORT = 5007

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(0.2)

ttl = struct.pack('b', 1)
sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, ttl)

while True:
    message = "Сервер обновлен"
    sock.sendto(message.encode(), (MULTICAST_GROUP, PORT))
    print(f"Сообщение \"{message}\" отправлено в группу.")
    time.sleep(5)