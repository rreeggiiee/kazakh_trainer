Тренажёр казахского языка (kazakh_trainer)

Структура
  app.py          Flask: страницы и API (запуск сайта)
  core/           логика: config, db, auth, words, training
  tools/          console.py (консольная версия), db_check.py (проверка базы)
  tests/          api_test.py (автотест API)
  database/       SQL-скрипт создания базы
  templates/      HTML-шаблоны страниц (вход, кабинет, словарь, тест, результат, история, ошибка)
  static/         style.css
  requirements.txt, .env.example, README.txt

Первый запуск (все команды из корневой папки)
  1. pip install -r requirements.txt
  2. Скопировать .env.example в .env и вписать свои данные.
  3. python app.py — открыть http://127.0.0.1:5000

Другие команды
  python -m tools.console     консольная версия
  python -m tools.db_check    проверка базы
  python -m tests.api_test    автотест API
