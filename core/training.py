import random
from datetime import date
from functools import reduce

from core.db import run_sql
from core.words import get_word, to_dict

INTERVALS = {1: 0, 2: 1, 3: 3, 4: 7, 5: 14}

NOUN_TOPICS = ["Семья", "Еда", "Учёба", "Дом"]

VOWELS = "аәеёиоөұүыіэюя"
HARD = "аоұыуя"
SOFT = "әөүіеэ"


def is_correct(answer, right):
    return " ".join(answer.lower().split()) == " ".join(right.lower().split())


def count_correct(results):
    return reduce(lambda total, r: total + (1 if r["right"] else 0), results, 0)


def save_answer(user_id, word_id, right):
    row = run_sql(
        "SELECT box FROM progress WHERE user_id = %s AND word_id = %s",
        (user_id, word_id),
        "one",
    )
    box = row[0] if row else 1
    new_box = min(box + 1, 5) if right else 1
    days = INTERVALS[new_box]
    plus_correct = 1 if right else 0
    plus_wrong = 0 if right else 1

    run_sql(
        """INSERT INTO progress (user_id, word_id, box, correct_count, wrong_count, next_review, last_review)
           VALUES (%s, %s, %s, %s, %s, CURRENT_DATE + %s, NOW())
           ON CONFLICT (user_id, word_id) DO UPDATE SET
               box = %s,
               correct_count = progress.correct_count + %s,
               wrong_count = progress.wrong_count + %s,
               next_review = CURRENT_DATE + %s,
               last_review = NOW()""",
        (user_id, word_id, new_box, plus_correct, plus_wrong, days,
         new_box, plus_correct, plus_wrong, days),
    )


def test_words():
    rows = run_sql(
        "SELECT id, word_kz, word_ru, category_id FROM words ORDER BY random() LIMIT 10",
        fetch="all",
    )
    return list(map(to_dict, rows))


def due_words(user_id):
    rows = run_sql(
        """SELECT w.id, w.word_kz, w.word_ru, w.category_id, p.next_review
           FROM progress p JOIN words w ON w.id = p.word_id
           WHERE p.user_id = %s""",
        (user_id,),
        "all",
    )
    due = list(filter(lambda r: r[4] <= date.today(), rows))
    random.shuffle(due)
    return list(map(to_dict, due))[:10]


def check_answer(user_id, word, answer):
    right = is_correct(answer, word["word_kz"])
    save_answer(user_id, word["id"], right)
    return {
        "question": word["word_ru"],
        "answer": answer,
        "right_answer": word["word_kz"],
        "right": right,
        "note": "",
    }


def save_test_result(user_id, results):
    if results:
        run_sql(
            "INSERT INTO test_results (user_id, total, correct) VALUES (%s, %s, %s)",
            (user_id, len(results), count_correct(results)),
        )


def plural(word):
    w = word.lower()
    last = w[-1]

    if last in VOWELS or last in "рйу":
        start, reason = "л", "слово заканчивается на гласную или на р, й, у"
    elif last in "лмнңжз":
        start, reason = "д", "слово заканчивается на л, м, н, ң, ж или з"
    elif last in "кқпстшщфхцчһбвгғд":
        start, reason = "т", "слово заканчивается на глухую согласную или на б, в, г, ғ, д"
    else:
        return None

    hard = True
    for ch in reversed(w):
        if ch in HARD:
            hard = True
            break
        if ch in SOFT:
            hard = False
            break

    reason += ", последняя гласная " + ("твёрдая" if hard else "мягкая")
    return start + ("ар" if hard else "ер"), reason


def endings_words():
    rows = run_sql(
        """SELECT w.id, w.word_kz, w.word_ru, w.category_id FROM words w
           JOIN categories c ON c.id = w.category_id
           WHERE c.name_ru = ANY(%s)""",
        (NOUN_TOPICS,),
        "all",
    )
    suitable = list(filter(lambda r: plural(r[1]) is not None, rows))
    return list(map(to_dict, random.sample(suitable, min(5, len(suitable)))))


def check_ending(word, answer):
    ending, reason = plural(word["word_kz"])
    right_answer = word["word_kz"] + ending
    right = is_correct(answer, right_answer)
    return {
        "question": word["word_kz"],
        "answer": answer,
        "right_answer": right_answer,
        "right": right,
        "note": "" if right else f"Окончание -{ending}, потому что {reason}.",
    }


def read_answers(word_ids, answers):
    pairs = []
    for word_id, answer in zip(word_ids, answers):
        if word_id.isdigit():
            word = get_word(int(word_id))
            if word:
                pairs.append((word, answer))
    return pairs


def test_history(user_id):
    rows = run_sql(
        """SELECT to_char(test_date, 'DD.MM.YYYY HH24:MI'), total, correct
           FROM test_results WHERE user_id = %s ORDER BY test_date DESC""",
        (user_id,),
        "all",
    )
    return list(map(
        lambda r: {"date": r[0], "total": r[1], "correct": r[2], "percent": r[2] * 100 // r[1]},
        rows,
    ))


def get_stats(user_id):
    total_words = run_sql("SELECT COUNT(*) FROM words", fetch="one")[0]
    learned = run_sql(
        "SELECT COUNT(*) FROM progress WHERE user_id = %s AND box = 5", (user_id,), "one"
    )[0]
    tests = run_sql(
        "SELECT COUNT(*) FROM test_results WHERE user_id = %s", (user_id,), "one"
    )[0]
    return {"total_words": total_words, "learned": learned, "tests": tests}
