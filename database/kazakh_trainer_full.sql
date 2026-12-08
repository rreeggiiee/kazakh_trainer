-- =====================================================================
--  База данных kazakh_trainer: 5 таблиц + словарь (8 тем, 72 слова)
--
--  Как восстановить в pgAdmin:
--    1. Databases → Create → Database → имя kazakh_trainer
--    2. Правый клик по kazakh_trainer → Query Tool
--    3. Открыть этот файл (кнопка с папкой) → F5
--  Повторный запуск безопасен: ничего не задвоится.
-- =====================================================================

-- Схема базы данных веб-приложения для изучения казахского языка
-- СУБД: PostgreSQL

-- Пользователи (личный кабинет)
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    login         VARCHAR(30)  NOT NULL UNIQUE,
    password_hash TEXT         NOT NULL,
    name          VARCHAR(100) NOT NULL,
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- Категории (темы) слов
CREATE TABLE IF NOT EXISTS categories (
    id      SERIAL PRIMARY KEY,
    name_kz VARCHAR(100) NOT NULL UNIQUE,
    name_ru VARCHAR(100) NOT NULL
);

-- Словарь
CREATE TABLE IF NOT EXISTS words (
    id          SERIAL PRIMARY KEY,
    word_kz     VARCHAR(100) NOT NULL,
    word_ru     VARCHAR(200) NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    level       VARCHAR(2)   NOT NULL DEFAULT 'A1',
    UNIQUE (word_kz, word_ru)
);

-- Прогресс пользователя по каждому слову (интервальное повторение, система Лейтнера)
-- box: номер «коробки» от 1 до 5; чем выше, тем реже повторяется слово
CREATE TABLE IF NOT EXISTS progress (
    user_id       INTEGER  NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    word_id       INTEGER  NOT NULL REFERENCES words(id) ON DELETE CASCADE,
    box           SMALLINT NOT NULL DEFAULT 1 CHECK (box BETWEEN 1 AND 5),
    correct_count INTEGER  NOT NULL DEFAULT 0,
    wrong_count   INTEGER  NOT NULL DEFAULT 0,
    next_review   DATE     NOT NULL DEFAULT CURRENT_DATE,
    last_review   TIMESTAMP,
    PRIMARY KEY (user_id, word_id)
);

-- Результаты тестов
CREATE TABLE IF NOT EXISTS test_results (
    id        SERIAL PRIMARY KEY,
    user_id   INTEGER   NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    test_date TIMESTAMP NOT NULL DEFAULT NOW(),
    total     INTEGER   NOT NULL CHECK (total > 0),
    correct   INTEGER   NOT NULL CHECK (correct >= 0)
);

-- Индексы для частых запросов
CREATE INDEX IF NOT EXISTS idx_words_category   ON words(category_id);
CREATE INDEX IF NOT EXISTS idx_progress_review  ON progress(user_id, next_review);


-- Словарь для урока 1: 8 тем и 72 слова (уровень A1)

-- 1. Темы
INSERT INTO categories (name_kz, name_ru) VALUES
('Сәлемдесу', 'Приветствие'),
('Отбасы', 'Семья'),
('Сандар', 'Числа'),
('Тамақ', 'Еда'),
('Түстер', 'Цвета'),
('Оқу', 'Учёба'),
('Етістіктер', 'Глаголы'),
('Үй', 'Дом')
ON CONFLICT (name_kz) DO NOTHING;

-- 2. Слова. Номер темы находится по её названию, поэтому порядок id не важен
INSERT INTO words (word_kz, word_ru, category_id, level)
SELECT v.word_kz, v.word_ru, c.id, 'A1'
FROM (VALUES
    -- Сәлемдесу
    ('сәлем', 'привет', 'Сәлемдесу'),
    ('сәлеметсіз бе', 'здравствуйте', 'Сәлемдесу'),
    ('рахмет', 'спасибо', 'Сәлемдесу'),
    ('кешіріңіз', 'извините', 'Сәлемдесу'),
    ('сау болыңыз', 'до свидания', 'Сәлемдесу'),
    ('қайырлы таң', 'доброе утро', 'Сәлемдесу'),
    ('қош келдіңіз', 'добро пожаловать', 'Сәлемдесу'),
    ('иә', 'да', 'Сәлемдесу'),
    ('жоқ', 'нет', 'Сәлемдесу'),
    -- Отбасы
    ('отбасы', 'семья', 'Отбасы'),
    ('ана', 'мама', 'Отбасы'),
    ('әке', 'папа', 'Отбасы'),
    ('ата', 'дедушка', 'Отбасы'),
    ('әже', 'бабушка', 'Отбасы'),
    ('аға', 'старший брат', 'Отбасы'),
    ('әпке', 'старшая сестра', 'Отбасы'),
    ('іні', 'младший брат', 'Отбасы'),
    ('бала', 'ребёнок', 'Отбасы'),
    ('дос', 'друг', 'Отбасы'),
    -- Сандар
    ('бір', 'один', 'Сандар'),
    ('екі', 'два', 'Сандар'),
    ('үш', 'три', 'Сандар'),
    ('төрт', 'четыре', 'Сандар'),
    ('бес', 'пять', 'Сандар'),
    ('алты', 'шесть', 'Сандар'),
    ('жеті', 'семь', 'Сандар'),
    ('сегіз', 'восемь', 'Сандар'),
    ('тоғыз', 'девять', 'Сандар'),
    ('он', 'десять', 'Сандар'),
    -- Тамақ
    ('нан', 'хлеб', 'Тамақ'),
    ('су', 'вода', 'Тамақ'),
    ('сүт', 'молоко', 'Тамақ'),
    ('ет', 'мясо', 'Тамақ'),
    ('алма', 'яблоко', 'Тамақ'),
    ('шай', 'чай', 'Тамақ'),
    ('тұз', 'соль', 'Тамақ'),
    ('қант', 'сахар', 'Тамақ'),
    ('бал', 'мёд', 'Тамақ'),
    ('жұмыртқа', 'яйцо', 'Тамақ'),
    -- Түстер
    ('ақ', 'белый', 'Түстер'),
    ('қара', 'чёрный', 'Түстер'),
    ('қызыл', 'красный', 'Түстер'),
    ('сары', 'жёлтый', 'Түстер'),
    ('жасыл', 'зелёный', 'Түстер'),
    ('көк', 'синий', 'Түстер'),
    ('қоңыр', 'коричневый', 'Түстер'),
    -- Оқу
    ('кітап', 'книга', 'Оқу'),
    ('дәптер', 'тетрадь', 'Оқу'),
    ('қалам', 'ручка', 'Оқу'),
    ('мектеп', 'школа', 'Оқу'),
    ('мұғалім', 'учитель', 'Оқу'),
    ('оқушы', 'ученик', 'Оқу'),
    ('сабақ', 'урок', 'Оқу'),
    ('сөз', 'слово', 'Оқу'),
    ('тіл', 'язык', 'Оқу'),
    -- Етістіктер
    ('бару', 'идти (туда)', 'Етістіктер'),
    ('келу', 'приходить', 'Етістіктер'),
    ('оқу', 'читать; учиться', 'Етістіктер'),
    ('жазу', 'писать', 'Етістіктер'),
    ('сөйлеу', 'говорить', 'Етістіктер'),
    ('тыңдау', 'слушать', 'Етістіктер'),
    ('жеу', 'есть (кушать)', 'Етістіктер'),
    ('ішу', 'пить', 'Етістіктер'),
    ('ұйықтау', 'спать', 'Етістіктер'),
    ('білу', 'знать', 'Етістіктер'),
    ('көру', 'видеть', 'Етістіктер'),
    -- Үй
    ('үй', 'дом', 'Үй'),
    ('есік', 'дверь', 'Үй'),
    ('терезе', 'окно', 'Үй'),
    ('үстел', 'стол', 'Үй'),
    ('орындық', 'стул', 'Үй'),
    ('бөлме', 'комната', 'Үй')
) AS v(word_kz, word_ru, category_kz)
JOIN categories c ON c.name_kz = v.category_kz
ON CONFLICT (word_kz, word_ru) DO NOTHING;

-- 3. Проверка: сколько слов в каждой теме
SELECT c.name_kz, c.name_ru, COUNT(w.id) AS слов
FROM categories c
LEFT JOIN words w ON w.category_id = c.id
GROUP BY c.id, c.name_kz, c.name_ru
ORDER BY c.id;
