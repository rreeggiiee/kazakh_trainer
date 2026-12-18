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
