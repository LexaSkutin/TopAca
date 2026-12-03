import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

def send_email_with_attachment():
    # Настройки SMTP-сервера
    smtp_server = 'smtp.example.com'
    smtp_port = 587
    username = 'your_email@example.com'
    password = 'your_password'
    
    # Настройки письма
    from_addr = 'your_email@example.com'
    to_addr = 'recipient@example.com'
    subject = 'Тестовое письмо с вложением'
    
    # Создание MIME-сообщения
    msg = MIMEMultipart()
    msg['From'] = from_addr
    msg['To'] = to_addr
    msg['Subject'] = subject
    
    # Текст письма
    body = 'Это тестовое письмо с вложением, отправленное через Python скрипт.'
    msg.attach(MIMEText(body, 'plain'))
    
    # Вложение файла
    filename = 'example.txt'
    attachment = open(filename, 'rb')
    
    part = MIMEBase('application', 'octet-stream')
    part.set_payload(attachment.read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', f'attachment; filename= {filename}')
    
    msg.attach(part)
    
    # Подключение к серверу и отправка
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(username, password)
        text = msg.as_string()
        server.sendmail(from_addr, to_addr, text)
        print('Письмо успешно отправлено!')
    except Exception as e:
        print(f'Ошибка при отправке письма: {e}')
    finally:
        server.quit()

if __name__ == '__main__':
    send_email_with_attachment()