from app import app

client = app.test_client()

response = client.get("/api/words")
print("GET /api/words:", response.status_code, "слов:", len(response.get_json()))

response = client.get("/api/words/1")
print("GET /api/words/1:", response.status_code, response.get_json())

response = client.get("/api/words/99999")
print("GET несуществующего слова:", response.status_code, response.get_json())

response = client.get("/api/words/abc")
print("GET с буквами вместо номера:", response.status_code, response.get_json())

response = client.post("/api/words", json={"word_kz": "қасық", "word_ru": "ложка", "category_id": 8})
print("POST (изменять словарь нельзя):", response.status_code, response.get_json())

response = client.delete("/api/words/1")
print("DELETE (изменять словарь нельзя):", response.status_code, response.get_json())
