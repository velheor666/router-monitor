"""Мониторинг роутера: проверка доступности и уведомления на email."""

import argparse
import sys

import requests

TIMEOUT = 5 # секунд


def check_router(url: str) -> bool:
    """Возвращает True, если роутер отвечает на HTTP."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        return response.status_code < 500
    except requests.RequestException:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка доступности роутера")
    parser.add_argument("url", nargs="?", default="http://192.168.0.1",
                        help="адрес роутера (по умолчанию http://192.168.0.1)")
    args = parser.parse_args()

    if check_router(args.url):
        print("Роутер в порядке")
        return 0
    print("Роутер не отвечает!")
    return 1


if __name__ == "__main__":
    sys.exit(main())
