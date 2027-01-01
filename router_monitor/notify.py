import json
import logging
import pathlib
import smtplib
import socket
from email.message import EmailMessage

log = logging.getLogger(__name__)
QUEUE_PATH = pathlib.Path("~/.cache/router_monitor/pending.json").expanduser()


class Notifier:
    def __init__(self, smtp_host, smtp_port, login, password, from_addr, to_addr):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.login = login
        self.password = password
        self.from_addr = from_addr
        self.to_addr = to_addr
        self._smtp_ip = None # кэш адреса почтового сервера
        self._pending = self._load_pending() # очередь неотправленных алертов

    def _load_pending(self):
        try:
            return [tuple(item) for item in json.loads(QUEUE_PATH.read_text())]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_pending(self):
        QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
        QUEUE_PATH.write_text(json.dumps(self._pending))

    def _resolve(self):
        if self._smtp_ip:
            return self._smtp_ip
        try:
            self._smtp_ip = socket.gethostbyname(self.smtp_host)
            return self._smtp_ip
        except socket.gaierror:
            return None

    def _try_send(self, subject, body):
        """Пытается отправить письмо. Очередь не трогает."""
        ip = self._resolve()
        if ip is None:
            return False
        msg = EmailMessage()
        msg["From"] = self.from_addr
        msg["To"] = self.to_addr
        msg["Subject"] = subject
        msg.set_content(body)
        try:
            if self.smtp_port == 465:
                server = smtplib.SMTP_SSL(ip, self.smtp_port, timeout=10)
            else:
                server = smtplib.SMTP(ip, self.smtp_port, timeout=10)
                server.starttls()
            with server:
                server.login(self.login, self.password)
                server.send_message(msg)
            return True
        except (OSError, smtplib.SMTPException) as e:
            log.error("Не удалось отправить письмо: %s", e)
            return False

    def send(self, subject, body):
        if self._try_send(subject, body):
            return True
        log.warning("SMTP-сервер не резолвится, алерт в очередь")
        self._pending.append((subject, body))
        self._save_pending()
        return False

    def flush_pending(self):
        if not self._pending:
            return
        log.info("Повторная отправка %d накопленных алертов", len(self._pending))
        self._pending = [item for item in self._pending if not self._try_send(*item)]
        self._save_pending()
