# router-monitor

Мониторинг доступности роутера: каждые N минут (задается в crontab, в примере 5 минут) проверяет HTTP-ответ
и шлёт письмо, если роутер не отвечает. Письма при недоступной сети
накапливаются в очереди и отправляются позже при появлении сети.

## Настройка

1. Создать `.env` рядом с кодом:

   SMTP_HOST=smtp.mail.ru (указать свой)
   SMTP_PORT=465
   SMTP_USER=почта_отправителя
   SMTP_PASSWORD=пароль_приложения 
    # пароль берется из почтового клиента в настройках --> пароль для приложений --> создать пароль
   ALERT_TO=почта_получателя
   ROUTER_URL=http://IP_Вашего роутера

2. Установить зависимости:

   python -m venv .venv
   .venv/bin/pip install requests python-dotenv

## Запуск вручную

.venv/bin/python -m router_monitor.main [адрес (http://IP_Вашего роутера)]

## Автозапуск (cron)

*/5 * * * * cd /home/sega/projects/router-monitor && .venv/bin/python -m router_monitor.main >> monitor.log 2>&1

Лог пишется в monitor.log.
