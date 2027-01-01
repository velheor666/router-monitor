"""Мониторинг роутера: проверка доступности и уведомления на email."""

import argparse
import logging
import os
import smtplib
import sys
import time
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import requests
from dotenv import load_dotenv

from router_monitor.notify import Notifier

TIMEOUT = 5 # секунд
ALERT_COOLDOWN = 3600 # секунд между письмами
ALERT_STAMP = Path(__file__).resolve().parent.parent / ".last_alert"

load_dotenv(Path(__file__).resolve().parent.parent / ".env")  # читает .env из любой папки
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Path(__file__).resolve().parent.parent / "monitor.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.mail.ru")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
ALERT_TO = os.getenv("ALERT_TO")


def send_alert(url, recipient) -> None:
    """Отправляет письмо о недоступности роутера."""
    msg = EmailMessage()
    msg["Subject"] = f"Роутер не отвечает: {url}"
    msg["From"] = SMTP_USER
    msg["To"] = recipient
    msg.set_content(
        f"Роутер {url} не отвечает.\n"
        f"Проверено: {datetime.now():%Y-%m-%d %H:%M:%S}"
    )
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)


def check_router(url: str) -> bool:
    """Возвращает True, если роутер отвечает на HTTP."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        return response.status_code < 500
    except requests.RequestException:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка доступности роутера")
    parser.add_argument(
                        "url", nargs="?",
                        default=os.environ.get("ROUTER_URL", "http://192.168.0.1"),
                        help="адрес роутера (по умолчанию из .env: ROUTER_URL)"
                        )
    parser.add_argument("--cooldown", type=int, default=ALERT_COOLDOWN,
                        help="пауза между письмами, секунд")
    parser.add_argument("--to", default=None,
                        help="получатель письма (перекрывает значение из .env)"
                        )
    args = parser.parse_args()

    recipient = args.to or ALERT_TO

    notifier = Notifier(
        smtp_host=SMTP_HOST,
        smtp_port=SMTP_PORT,
        login=SMTP_USER,
        password=SMTP_PASSWORD,
        from_addr=SMTP_USER,
        to_addr=recipient,
    )

    if check_router(args.url):
        logger.info("Роутер в порядке")
        notifier.flush_pending()
        return 0
    logger.warning("Роутер не отвечает!")
    now = time.time()
    try:
        last_alert = ALERT_STAMP.stat().st_mtime
    except FileNotFoundError:
        last_alert = 0.0
    if now - last_alert < args.cooldown:
        logger.warning("Письмо уже отправлялось за последний час - молчу")
    else:
        ok = notifier.send(
            f"Роутер не отвечает: {args.url}",
            f"Монитор не смог связаться с роутером {args.url}",
        )
        if ok:
            ALERT_STAMP.touch()
            logger.info("Уведомление отправлено")
        else:
            logger.warning("Сети нет, алерт ждет в очереди")
    notifier.flush_pending()
    return 1


if __name__ == "__main__":
    sys.exit(main())
