import psycopg2
from flask import Flask, jsonify, request

from words import add_word, all_words, check_word, delete_word, get_word, update_word

app = Flask(__name__)
app.json.ensure_ascii = False


def read_word_json():
    data = request.get_json(silent=True) or {}
    word_kz = str(data.get("word_kz", "")).strip()
    word_ru = str(data.get("word_ru", "")).strip()
    return word_kz, word_ru, data.get("category_id")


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
    if not delete_word(word_id):
        return jsonify({"error": "Слово не найдено"}), 404
    return jsonify({"deleted": word_id})


if __name__ == "__main__":
    app.run()

