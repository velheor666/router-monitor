# router-monitor

Мониторинг домашнего роутера: проверяет доступность шлюза и присылает
письмо, если роутер перестал отвечать. Письма сдерживаются cooldown-ом —
не чаще одного в час, чтобы не превращать падение сети в спам.

## Что умеет

- проверка доступности роутера по ping;
- запись результатов в `monitor.log`;
- email-уведомление о падении через SMTP;
- cooldown: повторные алерты не чаще раза в час;
- флаги `--cooldown` и `--to` для настройки без правки кода.

## Установка

Требуется Python 3. 

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e .

## Настройка

    cp .env.example .env

Заполните `.env` реальными значениями (SMTP_HOST, SMTP_PORT, SMTP_USER,
SMTP_PASSWORD, ALERT_TO). Файл `.env` не попадает в репозиторий — он
в `.gitignore`, там можно хранить пароли.

## Запуск

    python3 -m router_monitor

## Тесты

    pytest
