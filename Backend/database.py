import sqlite3

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()

    def connect(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False) # Это разрешит SQLite использовать соединение из разных потоков. Для учебного проекта этого достаточно.
        self.cursor = self.conn.cursor()

    def close(self):
        if self.conn:
            self.conn.close()

    def lastrowid(self):
        try:
            return self.cursor.lastrowid
        except Exception as e:
            print(f'ошибка при lastrowid. ERROR: {e}')
            self.conn.rollback()

    def execute(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
        except Exception as e:
            print(f'ошибка при execute. ERROR: {e}')
            self.conn.rollback()

    def fetchone(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Exception as e:
            print(f'ошибка при fetchone. ERROR: {e}')
            return None

    def fetchall(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f'ошибка при fetchall. ERROR: {e}')
            return []

    # создание таблиц

    def init_db(self): 

        # ЮЗЕРЫ
        self.execute('''
        CREATE TABLE IF NOT EXISTS users (
        telegram_id INTEGER PRIMARY KEY,
        joined_at TEXT
        )
        ''')

        # СПИСКИ
        self.execute('''
        CREATE TABLE IF NOT EXISTS lists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        created_at TEXT,
        status INTEGER DEFAULT 0,
        total_cost INTEGER
        )    
        ''')

        # АЙТЕМЫ
        self.execute('''
        CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        list_id INTEGER,
        name TEXT,
        is_bought INTEGER DEFAULT 0)
        ''')

        print('успешно.')