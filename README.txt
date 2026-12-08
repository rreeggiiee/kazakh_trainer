Тренажёр казахского языка (kazakh_trainer)

Файлы
  app.py        Flask: API /api/words (JSON)
  console.py    консольная программа
  config.py     настройки из .env
  db.py         run_sql
  auth.py       регистрация, вход, хеш пароля
  words.py      словарь, поиск, сортировка, CRUD слов
  training.py   тест, повторение, окончания
  db_check.py   проверка базы
  database/     схема базы и слова

API
  GET    /api/words          все слова
  GET    /api/words/<id>     одно слово
  POST   /api/words          добавить слово
  PUT    /api/words/<id>     изменить слово
  DELETE /api/words/<id>     удалить слово

Первый запуск
  1. pip install -r requirements.txt
  2. Скопировать .env.example в .env и вписать свои данные.
  3. python app.py — сервер на http://127.0.0.1:5000/api/words
