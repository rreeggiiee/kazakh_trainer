import psycopg2

from core.config import DB


def run_sql(sql, params=None, fetch=None):
    try:
        conn = psycopg2.connect(**DB)
    except psycopg2.OperationalError as error:
        print("Ошибка подключения к базе: проверьте .env и что PostgreSQL запущен")
        print("Причина:", error)
        raise
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        result = None
        if fetch == "one":
            result = cur.fetchone()
        elif fetch == "all":
            result = cur.fetchall()
        conn.commit()
        return result
    finally:
        conn.close()
