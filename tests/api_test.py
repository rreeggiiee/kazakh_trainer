from app import app
from core.auth import register

register("api_tester", "test123", "Тест")
client = app.test_client()

word = {"word_kz": "қасық", "word_ru": "ложка", "category_id": 8}

response = client.post("/api/words", json=word)
print("POST без входа:", response.status_code, response.get_json())

response = client.post("/api/login", json={"login": "api_tester", "password": "неверный"})
print("Вход с неверным паролем:", response.status_code, response.get_json())

response = client.post("/api/login", json={"login": "api_tester", "password": "test123"})
print("Вход:", response.status_code, response.get_json())

response = client.get("/api/words")
print("GET /api/words:", response.status_code, "слов:", len(response.get_json()))

response = client.get("/api/words/1")
print("GET /api/words/1:", response.status_code, response.get_json())

response = client.post("/api/words", json=word)
print("POST:", response.status_code, response.get_json())
word_id = response.get_json().get("id")

response = client.post("/api/words", json=word)
print("POST то же слово (UNIQUE):", response.status_code, response.get_json())

response = client.post("/api/words", json={"word_kz": "", "word_ru": "ложка", "category_id": 8})
print("POST пустое слово:", response.status_code, response.get_json())

response = client.post("/api/words", json={"word_kz": "а" * 101, "word_ru": "ложка", "category_id": 8})
print("POST слишком длинное слово (VARCHAR):", response.status_code, response.get_json())

response = client.post("/api/words", json={"word_kz": "қасық", "word_ru": "ложка", "category_id": 999})
print("POST неверная тема:", response.status_code, response.get_json())

response = client.put(f"/api/words/{word_id}", json={"word_kz": "қасық", "word_ru": "ложечка", "category_id": 8})
print("PUT:", response.status_code, response.get_json())

response = client.put("/api/words/99999", json=word)
print("PUT несуществующего:", response.status_code, response.get_json())

response = client.delete(f"/api/words/{word_id}")
print("DELETE:", response.status_code, response.get_json())

response = client.get(f"/api/words/{word_id}")
print("GET удалённого:", response.status_code, response.get_json())

response = client.post("/api/logout")
print("Выход:", response.status_code, response.get_json())
