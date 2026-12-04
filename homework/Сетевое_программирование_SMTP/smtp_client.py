"""SMTP-клиент для отправки письма с текстом, файлом и HTML-вложением."""

import smtplib
from email.message import EmailMessage
from pathlib import Path

SMTP_HOST = "127.0.0.1"
SMTP_PORT = 1025
SENDER = "karpenko@student.local"
RECIPIENT = "teacher@academy.local"


def main() -> None:
    msg = EmailMessage()
    msg["Subject"] = "Отчёт по лабораторной работе (SMTP)"
    msg["From"] = SENDER
    msg["To"] = RECIPIENT

    # 1. Обычный текст
    msg.set_content("Здравствуйте! Во вложении приложены отчёт и HTML-страница.")

    # 2. HTML-версия письма
    msg.add_alternative(
        "<html><body><h3>Лабораторная работа</h3><p>Письмо отправлено через Python <b>smtplib</b>.</p></body></html>",
        subtype="html",
    )

    # 3. Прикреплённый текстовый файл
    attach_path = Path("attachment.txt")
    attach_path.write_text("Содержимое вложенного файла от студента Карпенко В.", encoding="utf-8")
    msg.add_attachment(
        attach_path.read_bytes(),
        maintype="text",
        subtype="plain",
        filename=attach_path.name,
    )

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
        server.send_message(msg)

    print(f"[SMTP-клиент] Письмо успешно отправлено на {SMTP_HOST}:{SMTP_PORT}")
    print(f"[SMTP-клиент] Отправитель: {SENDER} -> Получатель: {RECIPIENT}")
    print("[SMTP-клиент] Вложения: text/plain, text/html, attachment.txt")


if __name__ == "__main__":
    main()
