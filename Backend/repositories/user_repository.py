from database import Database

class UserRepository:
    # соединиться с БД + создать пульт управления типо

    def __init__(self, db):
        self.db = db

    # создать юзера

    def add_user(self, telegram_id, joined_at): 
        self.db.execute('INSERT INTO users (telegram_id, joined_at) VALUES (?, ?)', (telegram_id, joined_at))

    # получить юзера

    def get_user(self, telegram_id):
        data = self.db.fetchone('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
        return data

    # получить всех юзеров

    def get_all_users(self):
        data = self.db.fetchall('SELECT * FROM users')
        return data

    def get_lists(self, telegram_id):
        lists = self.db.fetchall('SELECT * FROM lists WHERE user_id = ?', (telegram_id,))

        if lists:
            return lists
        else:
            return []

    # получить предметы юзера

    def get_user_items(self, user_id):
        # 1. Склеиваем (JOIN) колонку list_id в items с колонкой id в lists
        # 2. ну и тк у нас SELECT мы берем то, где в системе lists по юзер айди совпадает

        items = self.db.fetchall('''
        SELECT items.*
        FROM items
        JOIN lists on items.list_id = lists.id 
        WHERE lists.user_id = ?
        ''', (user_id,)) # выбрать предметы, соединив списки с предметами С УСЛВОИЕМ 1: где в предметах list_id сходит с id в списках. С УСЛОВИЕМ 2: выбрать предметы где в соединившейся таблице сходятся user_id (в части lists)

        if items:
            return items
        else:
            return []