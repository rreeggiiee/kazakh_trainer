Тренажёр казахского языка (kazakh_trainer)

Файлы
  app.py        Flask: вход через API и API /api/words (JSON)
  api_test.py   автотест API
  console.py    консольная программа
  config.py     настройки из .env (теперь нужен SECRET_KEY)
  db.py, auth.py, words.py, training.py, db_check.py, database/

API
  POST   /api/login          вход (JSON: login, password)
  POST   /api/logout         выход
  GET    /api/words          все слова
  GET    /api/words/<id>     одно слово
  POST   /api/words          добавить слово (нужно войти)
  PUT    /api/words/<id>     изменить слово (нужно войти)
  DELETE /api/words/<id>     удалить слово (нужно войти)

SECRET_KEY можно получить командой:
  python -c "import secrets; print(secrets.token_hex(32))"

Первый запуск
  1. pip install -r requirements.txt
  2. Скопировать .env.example в .env и вписать свои данные.
  3. python api_test.py
  4. python app.py
