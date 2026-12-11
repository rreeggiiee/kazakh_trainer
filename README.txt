Тренажёр казахского языка (kazakh_trainer)

Файлы
  app.py        Flask: страницы и API
  templates/    base, index (вход и регистрация), cabinet, dictionary, quiz, result, error
  static/       style.css
  api_test.py   автотест API
  console.py, config.py, db.py, auth.py, words.py, training.py, db_check.py, database/

Первый запуск
  1. pip install -r requirements.txt
  2. Скопировать .env.example в .env и вписать свои данные.
  3. python app.py — открыть http://127.0.0.1:5000
