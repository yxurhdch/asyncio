import sqlite3

# Подключение к базе данных SQLite (создаст файл sw_characters.db, если не существует)
conn = sqlite3.connect('sw_characters.db')
c = conn.cursor()

# Создание таблицы, если она не существует
c.execute('''
CREATE TABLE IF NOT EXISTS characters (
    id INTEGER PRIMARY KEY,
    name TEXT,
    birth_year TEXT,
    eye_color TEXT,
    gender TEXT,
    hair_color TEXT,
    homeworld TEXT,
    mass TEXT,
    skin_color TEXT
)
''')

conn.commit()
conn.close()