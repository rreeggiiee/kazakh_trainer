from getpass import getpass

from core.auth import login_user, register
from core.training import (
    check_answer, check_ending, count_correct, due_words, endings_words,
    get_stats, save_test_result, test_words,
)
from core.words import all_words, get_topics, search_words, topic_words


def cabinet(user):
    stats = get_stats(user["id"])
    print("\n===== Личный кабинет =====")
    print(f"Сәлем, {user['name']}!")
    print(f"Дата регистрации: {user['created_at']}")
    print(f"Слов в словаре:   {stats['total_words']}")
    print(f"Выучено слов:     {stats['learned']}")
    print(f"Пройдено тестов:  {stats['tests']}")


def ask(words, task, text_of, check):
    results = []
    for number, word in enumerate(words, start=1):
        answer = input(f"\n{number}/{len(words)}. {task}: «{text_of(word)}»\n> ")
        result = check(word, answer)
        if result["right"]:
            print("Верно!")
        else:
            print(f"Неверно. Правильно: {result['right_answer']}. {result['note']}")
        results.append(result)
    print(f"\nРезультат: {count_correct(results)} из {len(results)}")
    return results


def show_words(words):
    if not words:
        print("Ничего не найдено")
        return
    print("\n".join(map(lambda w: f"  {w['word_kz']} — {w['word_ru']}", words)))
    print(f"Всего: {len(words)}")


def dictionary_menu():
    while True:
        print("\n--- Словарь ---")
        print("1 - Поиск слова")
        print("2 - Слова по теме")
        print("3 - Все слова по алфавиту")
        print("0 - Назад")
        choice = input("> ").strip()

        if choice == "1":
            text = input("Что искать: ").strip()
            if not text:
                print("Введите хотя бы одну букву")
                continue
            show_words(search_words(text))
        elif choice == "2":
            topics = get_topics()
            for number, topic in enumerate(topics, start=1):
                print(f"{number} - {topic['name_kz']} ({topic['name_ru']})")
            pick = input("Номер темы: ").strip()
            if not pick.isdigit() or not 1 <= int(pick) <= len(topics):
                print("Нет такой темы")
                continue
            show_words(topic_words(topics[int(pick) - 1]["id"]))
        elif choice == "3":
            show_words(all_words())
        elif choice == "0":
            break
        else:
            print("Нет такого пункта")


def user_menu(user):
    while True:
        print(f"\n=== Меню: {user['name']} ===")
        print("1 - Тест по словам")
        print("2 - Повторение на сегодня")
        print("3 - Тренажёр окончаний")
        print("4 - Словарь и поиск")
        print("5 - Мой кабинет")
        print("0 - Выйти из аккаунта")
        choice = input("> ").strip()

        if choice == "1":
            results = ask(test_words(), "Переведите на казахский", lambda w: w["word_ru"],
                          lambda w, a: check_answer(user["id"], w, a))
            save_test_result(user["id"], results)
        elif choice == "2":
            words = due_words(user["id"])
            if not words:
                print("На сегодня повторять нечего. Пройдите тест, чтобы добавить слова.")
                continue
            ask(words, "Переведите на казахский", lambda w: w["word_ru"],
                lambda w, a: check_answer(user["id"], w, a))
        elif choice == "3":
            ask(endings_words(), "Поставьте во множественное число",
                lambda w: f"{w['word_kz']} ({w['word_ru']})", check_ending)
        elif choice == "4":
            dictionary_menu()
        elif choice == "5":
            cabinet(user)
        elif choice == "0":
            print("Вы вышли из аккаунта")
            break
        else:
            print("Нет такого пункта")


if __name__ == "__main__":
    while True:
        print("\n=== Тренажёр казахского языка ===")
        print("1 - Регистрация")
        print("2 - Вход")
        print("0 - Выход")
        choice = input("> ").strip()

        if choice == "1":
            login = input("Логин: ")
            name = input("Имя: ")
            password = getpass("Пароль (символы не отображаются): ")
            if password != getpass("Повторите пароль: "):
                print("Пароли не совпадают")
            else:
                print(register(login, password, name) or "Регистрация прошла успешно! Теперь войдите.")
        elif choice == "2":
            user = login_user(input("Логин: "), getpass("Пароль: "))
            if user:
                cabinet(user)
                user_menu(user)
            else:
                print("Неверный логин или пароль")
        elif choice == "0":
            print("Сау болыңыз!")
            break
        else:
            print("Нет такого пункта, выберите 1, 2 или 0")
