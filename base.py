import sqlite3
from pathlib import Path

# Гарантируем, что база всегда создаётся в папке проекта, независимо от места запуска
DB_PATH = Path(__file__).resolve().parent / 'translate.db'


def create_table_users():
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id BIGINT UNIQUE,
        username TEXT,
        phone TEXT
    );
    ''')
    db.commit()
    db.close()


def create_table_history():
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER NOT NULL,
        leng_from TEXT,
        leng_to TEXT,
        original_text TEXT NOT NULL,
        translated_text TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    db.commit()
    db.close()


def init_db():
    create_table_users()
    create_table_history()


def get_users_by_id(chat_id):
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute('''SELECT * FROM users WHERE chat_id = ?''', (chat_id,))
    users = cursor.fetchone()
    db.close()
    return users


def save_user_data(chat_id, username, phone):
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute(
        '''INSERT OR IGNORE INTO users(chat_id, username, phone) VALUES (?, ?, ?)''',
        (chat_id, username, phone)
    )
    db.commit()
    db.close()


def save_translate(chat_id, leng_from, leng_to, original_text, translated_text):
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute('''
    INSERT INTO history(chat_id, leng_from, leng_to, original_text, translated_text) 
    VALUES (?, ?, ?, ?, ?)''', (chat_id, leng_from, leng_to, original_text, translated_text))
    db.commit()
    db.close()


def get_history(chat_id):
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    cursor.execute('''
    SELECT leng_from, leng_to, original_text, translated_text  
    FROM history 
    WHERE chat_id = ?
    ORDER BY id DESC 
    LIMIT 10
    ''', (chat_id,))
    history = cursor.fetchall()
    db.close()
    return history
