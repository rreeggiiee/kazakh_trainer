import psycopg2

from core.config import DB
from core.db import run_sql

COUNTS = {
    "users": "SELECT COUNT(*) FROM users",
    "categories": "SELECT COUNT(*) FROM categories",
    "words": "SELECT COUNT(*) FROM words",
    "progress": "SELECT COUNT(*) FROM progress",
    "test_results": "SELECT COUNT(*) FROM test_results",
}

try:
    version = run_sql("SELECT version()", fetch="one")[0]
except psycopg2.OperationalError as error:
    print("Нет подключения к базе:", error)
    raise SystemExit(1)

print("Подключение есть:", version)
print("База:", DB["dbname"])
print("Кодировка:", run_sql("SHOW server_encoding", fetch="one")[0])

for table, sql in COUNTS.items():
    print(f"{table}: {run_sql(sql, fetch='one')[0]} строк")

no_topic = run_sql("SELECT word_kz FROM words WHERE category_id IS NULL", fetch="all")
if no_topic:
    print("Слова без темы:", ", ".join(map(lambda r: r[0], no_topic)))
else:
    print("Слов без темы нет")

late = run_sql(
    "SELECT COUNT(*) FROM progress WHERE next_review < CURRENT_DATE - 30", fetch="one"
)[0]
print("Слов, где повторение просрочено больше чем на месяц:", late)
