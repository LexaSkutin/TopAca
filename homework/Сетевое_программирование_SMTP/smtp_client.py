"""SMTP-клиент для отправки составного письма (текст + HTML + вложение файла)."""

from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

SMTP_HOST = os.getenv("SMTP_HOST", "127.0.0.1")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
SENDER = "karpenko@student.academy.local"
RECIPIENT = "teacher@academy.local"
ATTACHMENT_NAME = "attachment.txt"


def main() -> None:
    attach_path = Path(ATTACHMENT_NAME)
    if not attach_path.exists():
        attach_path.write_text(
            "Отчётный файл-вложение к заданию №7 (SMTP).\n"
            "Студент: Карпенко Владислав\n"
            "Статус проверки: отправлено через smtplib.SMTP + EmailMessage.",
            encoding="utf-8",
        )

    msg = EmailMessage()
    msg["Subject"] = "Отчёт по лабораторной работе №7 (SMTP)"
    msg["From"] = SENDER
    msg["To"] = RECIPIENT

    # 1. Текстовая часть (plain text)
    msg.set_content(
        "Здравствуйте!\n"
        "Письмо сформировано скриптом на Python с использованием smtplib и EmailMessage.\n"
        "В письме содержатся: обычный текст, HTML-версия и текстовый файл во вложении."
    )

    # 2. Альтернативная HTML-часть
    html_body = """<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"></head>
<body style="font-family: Arial, sans-serif; color: #222;">
  <h2 style="color: #1565c0;">Лабораторная работа №7 — Протокол SMTP</h2>
  <p>Это <b>HTML-версия</b> электронного письма, отправленного через библиотеку <code>smtplib</code>.</p>
  <table border="1" cellpadding="6" cellspacing="0" style="border-collapse: collapse;">
    <tr><th>Отправитель</th><td>karpenko@student.academy.local</td></tr>
    <tr><th>Получатель</th><td>teacher@academy.local</td></tr>
    <tr><th>Вложение</th><td>attachment.txt</td></tr>
  </table>
</body>
</html>"""
    msg.add_alternative(html_body, subtype="html")

    # 3. Файловое вложение
    attach_bytes = attach_path.read_bytes()
    msg.add_attachment(
        attach_bytes,
        maintype="text",
        subtype="plain",
        filename=attach_path.name,
    )

    print(f"[SMTP-клиент] Подключение к {SMTP_HOST}:{SMTP_PORT}...")
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
        # Включаем подробную трассировку команд протокола SMTP
        server.set_debuglevel(1)
        server.send_message(msg)

    print("-" * 55)
    print(f"[SMTP-клиент] Письмо успешно отправлено: {SENDER} -> {RECIPIENT}")
    print(f"[SMTP-клиент] Включены части: text/plain, text/html и файл '{attach_path.name}' ({len(attach_bytes)} байт)")


if __name__ == "__main__":
    main()
