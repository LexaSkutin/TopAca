from ftplib import FTP
import sys

def download_file(host, username, password, directory, filename):
    """
    Подключается к FTP-серверу и скачивает указанный файл
    
    :param host: Адрес FTP-сервера
    :param username: Имя пользователя
    :param password: Пароль
    :param directory: Директория на сервере
    :param filename: Имя файла для скачивания
    """
    try:
        # Создаем соединение с FTP-сервером
        with FTP(host) as ftp:
            print(f"Connecting to {host}...")
            
            # Аутентификация
            ftp.login(user=username, passwd=password)
            print("Login successful.")
            
            # Переходим в указанную директорию
            if directory:
                ftp.cwd(directory)
                print(f"Changed to directory: {directory}")
            
            # Скачиваем файл
            with open(filename, 'wb') as local_file:
                ftp.retrbinary(f'RETR {filename}', local_file.write)
            print(f"File '{filename}' downloaded successfully.")
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    # Параметры подключения к публичному FTP-серверу
    HOST = "ftp.example.com"
    USERNAME = "anonymous"
    PASSWORD = ""
    DIRECTORY = "pub"
    FILENAME = "example.txt"
    
    # Выполняем скачивание файла
    download_file(HOST, USERNAME, PASSWORD, DIRECTORY, FILENAME)