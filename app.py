import psycopg2
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for

from core.auth import login_user, register
from core.config import SECRET_KEY
from core.training import (
    check_answer, check_ending, count_correct, due_words, endings_words,
    get_stats, plural, read_answers, save_test_result, test_words,
)
from core.words import (
    add_word, all_words, check_word, delete_word, get_topics, get_word,
    search_words, topic_words, update_word,
)

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.json.ensure_ascii = False


def current_user():
    return session.get("user")


@app.errorhandler(psycopg2.OperationalError)
def database_error(error):
    return render_template(
        "error.html",
        message="Нет связи с базой данных. Проверьте, что PostgreSQL запущен и пароль в .env верный.",
    ), 500


@app.get("/")
def index():
    if current_user():
        return redirect(url_for("cabinet"))
    return render_template("index.html")


@app.post("/register")
def register_page():
    password = request.form.get("password", "")
    if password != request.form.get("password2", ""):
        flash("Пароли не совпадают")
        return redirect(url_for("index"))
    error = register(request.form.get("login", ""), password, request.form.get("name", ""))
    flash(error or "Регистрация прошла успешно! Теперь войдите.")
    return redirect(url_for("index"))


@app.post("/login")
def login_page():
    user = login_user(request.form.get("login", ""), request.form.get("password", ""))
    if not user:
        flash("Неверный логин или пароль")
        return redirect(url_for("index"))
    session["user"] = user
    return redirect(url_for("cabinet"))


@app.post("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))


@app.get("/cabinet")
def cabinet():
    user = current_user()
    if not user:
        return redirect(url_for("index"))
    return render_template("cabinet.html", user=user, stats=get_stats(user["id"]))


@app.get("/dictionary")
def dictionary():
    if not current_user():
        return redirect(url_for("index"))
    text = request.args.get("q", "").strip()
    topic = request.args.get("topic", "")
    if text:
        words = search_words(text)
    elif topic.isdigit():
        words = topic_words(int(topic))
    else:
        words = all_words()
    return render_template("dictionary.html", words=words, topics=get_topics(), text=text)


@app.get("/test")
def test():
    if not current_user():
        return redirect(url_for("index"))
    questions = list(map(lambda w: {"id": w["id"], "text": w["word_ru"]}, test_words()))
    return render_template(
        "quiz.html", title="Тест по словам", task="Переведите на казахский",
        questions=questions, action=url_for("test_check"),
    )


@app.post("/test")
def test_check():
    user = current_user()
    if not user:
        return redirect(url_for("index"))
    pairs = read_answers(request.form.getlist("word_id"), request.form.getlist("answer"))
    results = [check_answer(user["id"], word, answer) for word, answer in pairs]
    save_test_result(user["id"], results)
    return render_template(
        "result.html", title="Результат теста", results=results, correct=count_correct(results),
    )


@app.get("/review")
def review():
    user = current_user()
    if not user:
        return redirect(url_for("index"))
    words = due_words(user["id"])
    if not words:
        flash("На сегодня повторять нечего. Пройдите тест, чтобы добавить слова.")
        return redirect(url_for("cabinet"))
    questions = list(map(lambda w: {"id": w["id"], "text": w["word_ru"]}, words))
    return render_template(
        "quiz.html", title="Повторение на сегодня", task="Переведите на казахский",
        questions=questions, action=url_for("review_check"),
    )


@app.post("/review")
def review_check():
    user = current_user()
    if not user:
        return redirect(url_for("index"))
    pairs = read_answers(request.form.getlist("word_id"), request.form.getlist("answer"))
    results = [check_answer(user["id"], word, answer) for word, answer in pairs]
    return render_template(
        "result.html", title="Результат повторения", results=results, correct=count_correct(results),
    )


@app.get("/endings")
def endings():
    if not current_user():
        return redirect(url_for("index"))
    questions = list(map(
        lambda w: {"id": w["id"], "text": f"{w['word_kz']} ({w['word_ru']})"}, endings_words()
    ))
    return render_template(
        "quiz.html", title="Тренажёр окончаний", task="Поставьте во множественное число",
        questions=questions, action=url_for("endings_check"),
    )


@app.post("/endings")
def endings_check():
    if not current_user():
        return redirect(url_for("index"))
    pairs = read_answers(request.form.getlist("word_id"), request.form.getlist("answer"))
    results = [
        check_ending(word, answer)
        for word, answer in pairs
        if plural(word["word_kz"]) is not None
    ]
    return render_template(
        "result.html", title="Результат тренажёра", results=results, correct=count_correct(results),
    )


def read_word_json():
    data = request.get_json(silent=True) or {}
    word_kz = str(data.get("word_kz", "")).strip()
    word_ru = str(data.get("word_ru", "")).strip()
    return word_kz, word_ru, data.get("category_id")


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    user = login_user(str(data.get("login", "")), str(data.get("password", "")))
    if not user:
        return jsonify({"error": "Неверный логин или пароль"}), 401
    session["user"] = user
    return jsonify(user)


@app.post("/api/logout")
def api_logout():
    session.pop("user", None)
    return jsonify({"ok": True})


@app.get("/api/words")
def api_words():
    return jsonify(all_words())


@app.get("/api/words/<int:word_id>")
def api_word(word_id):
    word = get_word(word_id)
    if word is None:
        return jsonify({"error": "Слово не найдено"}), 404
    return jsonify(word)


@app.post("/api/words")
def api_add_word():
    if not current_user():
        return jsonify({"error": "Нужно войти"}), 401
    word_kz, word_ru, category_id = read_word_json()
    error = check_word(word_kz, word_ru, category_id)
    if error:
        return jsonify({"error": error}), 400
    try:
        word_id = add_word(word_kz, word_ru, category_id)
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "Такое слово уже есть"}), 409
    return jsonify(get_word(word_id)), 201


@app.put("/api/words/<int:word_id>")
def api_update_word(word_id):
    if not current_user():
        return jsonify({"error": "Нужно войти"}), 401
    word_kz, word_ru, category_id = read_word_json()
    error = check_word(word_kz, word_ru, category_id)
    if error:
        return jsonify({"error": error}), 400
    try:
        updated = update_word(word_id, word_kz, word_ru, category_id)
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "Такое слово уже есть"}), 409
    if not updated:
        return jsonify({"error": "Слово не найдено"}), 404
    return jsonify(get_word(word_id))


@app.delete("/api/words/<int:word_id>")
def api_delete_word(word_id):
    if not current_user():
        return jsonify({"error": "Нужно войти"}), 401
    if not delete_word(word_id):
        return jsonify({"error": "Слово не найдено"}), 404
    return jsonify({"deleted": word_id})


if __name__ == "__main__":
    app.run()
