Тренажёр казахского языка (kazakh_trainer)

Веб-приложение на Flask и PostgreSQL для изучения казахских слов.
Словарь: 72 слова в 8 темах.

Возможности
  - регистрация и вход, пароли хранятся в виде хэша Argon2id
  - личный кабинет: выучено слов, пройдено тестов, история тестов
  - тест из 10 случайных слов
  - повторение по системе Лейтнера (5 коробок, интервалы 0, 1, 3, 7, 14 дней)
  - тренажёр окончаний множественного числа (-лар/-лер, -дар/-дер, -тар/-тер)
  - словарь: поиск, фильтр по теме, сортировка по казахскому алфавиту
  - JSON API для чтения словаря: все слова и одно слово по номеру
  - консольная версия

Структура
  app.py          Flask: страницы и API (запуск сайта)
  core/           логика: config, db, auth, words, training
  tools/          console.py (консольная версия), db_check.py (проверка базы),
                  cascade_check.py (проверка ON DELETE CASCADE)
  tests/          api_test.py (автотест API)
  database/       kazakh_trainer_full.sql: таблицы и словарь
  templates/      HTML-шаблоны страниц (вход, кабинет, словарь, тест, результат, история, ошибка)
  static/         style.css
  requirements.txt, .env.example, README.txt

Установка
  1. Создать базу kazakh_trainer в pgAdmin, открыть Query Tool,
     загрузить database/kazakh_trainer_full.sql и нажать F5.
  2. pip install -r requirements.txt
  3. Скопировать .env.example в .env и вписать пароль PostgreSQL и SECRET_KEY.
     Случайный SECRET_KEY можно получить командой:
     python -c "import secrets; print(secrets.token_hex(32))"
  4. python app.py — открыть http://127.0.0.1:5000

Другие команды (из корневой папки)
  python -m tools.console        консольная версия
  python -m tools.db_check       проверка базы
  python -m tools.cascade_check  проверка каскадного удаления
  python -m tests.api_test       автотест API

Технологии: Python 3, Flask, Jinja2, PostgreSQL, psycopg2, python-dotenv, argon2-cffi
