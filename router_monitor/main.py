"""Мониторинг роутера: проверка доступности и уведомления на email."""

import sys

import requests

DEFAULT_URL = "http://192.168.0.1" #адрес админки роутера
TIMEOUT = 5 # секунд


def check_router(url: str = DEFAULT_URL) -> bool:
    """Возвращает True, если роутер отвечает на HTTP."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        return response.status_code < 500
    except requests.RequestException:
        return False


def main() -> int:
    if check_router():
        print("Роутер в порядке")
        return 0
    print("Роутер не отвечает!")
    return 1


if __name__ == "__main__":
    sys.exit(main())
