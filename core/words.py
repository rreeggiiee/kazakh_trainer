from core.db import run_sql

KAZ_ALPHABET = "аәбвгғдеёжзийкқлмнңоөпрстуұүфхһцчшщъыіьэюя"


def kaz_key(word):
    return [
        KAZ_ALPHABET.index(ch) if ch in KAZ_ALPHABET else len(KAZ_ALPHABET)
        for ch in word.lower()
    ]


def to_dict(row):
    return {"id": row[0], "word_kz": row[1], "word_ru": row[2], "category_id": row[3]}


def sort_kaz(words):
    return sorted(words, key=lambda w: kaz_key(w["word_kz"]))


def all_words():
    rows = run_sql("SELECT id, word_kz, word_ru, category_id FROM words", fetch="all")
    return sort_kaz(list(map(to_dict, rows)))


def search_words(text):
    text = " ".join(text.lower().split())
    return list(filter(
        lambda w: text in w["word_kz"].lower() or text in w["word_ru"].lower(),
        all_words(),
    ))


def topic_words(topic_id):
    rows = run_sql(
        "SELECT id, word_kz, word_ru, category_id FROM words WHERE category_id = %s",
        (topic_id,),
        "all",
    )
    return sort_kaz(list(map(to_dict, rows)))


def get_topics():
    rows = run_sql("SELECT id, name_kz, name_ru FROM categories ORDER BY id", fetch="all")
    return list(map(lambda r: {"id": r[0], "name_kz": r[1], "name_ru": r[2]}, rows))


def get_word(word_id):
    row = run_sql(
        "SELECT id, word_kz, word_ru, category_id FROM words WHERE id = %s",
        (word_id,),
        "one",
    )
    return to_dict(row) if row else None


def check_word(word_kz, word_ru, category_id):
    if not word_kz or not word_ru:
        return "Заполните слово и перевод (word_kz и word_ru)"
    if len(word_kz) > 100 or len(word_ru) > 200:
        return "Слово должно быть не длиннее 100 символов, перевод — не длиннее 200"
    if not isinstance(category_id, int):
        return "Номер темы (category_id) должен быть числом"
    if not run_sql("SELECT id FROM categories WHERE id = %s", (category_id,), "one"):
        return "Темы с таким номером нет"
    return None


def add_word(word_kz, word_ru, category_id):
    row = run_sql(
        "INSERT INTO words (word_kz, word_ru, category_id) VALUES (%s, %s, %s) RETURNING id",
        (word_kz, word_ru, category_id),
        "one",
    )
    return row[0]


def update_word(word_id, word_kz, word_ru, category_id):
    row = run_sql(
        "UPDATE words SET word_kz = %s, word_ru = %s, category_id = %s WHERE id = %s RETURNING id",
        (word_kz, word_ru, category_id, word_id),
        "one",
    )
    return row is not None


def delete_word(word_id):
    row = run_sql("DELETE FROM words WHERE id = %s RETURNING id", (word_id,), "one")
    return row is not None
