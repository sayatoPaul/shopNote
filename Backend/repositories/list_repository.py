from database import Database

class ListRepository:
    # соединиться с БД + создать пульт управления типо
    def __init__(self, db):
        self.db = db

    # создать список

    def add_list(self, user_id, name, created_at, total_cost):
        self.db.execute('INSERT INTO lists (user_id, name, created_at, total_cost) VALUES (?, ?, ?, ?)', (user_id, name, created_at, total_cost))
        new_list_id = self.db.lastrowid()

        return new_list_id

    # получить НАЗВАНИЕ зная АЙДИ ЛИСТА

    def get_list_name(self, id):
        list_name = self.db.fetchone('SELECT name FROM lists WHERE id = ?', (id,))
        return list_name
    
    # получить ЮЗЕР АЙДИ зная ЛИСТ

    def get_user_id(self, list_id):
        user_id = self.db.fetchone('SELECT user_id FROM lists WHERE id = ?', (list_id,))
        return user_id

    # удалить список

    def delete_list(self, list_id):
        self.db.execute('DELETE FROM items WHERE list_id = ?', (list_id,))
        self.db.execute('DELETE FROM lists WHERE id = ?', (list_id,))
        return {"status": "deleted"}

    # взять дату создания

    def created_at_list(self, list_id):
        created_at = self.db.fetchone('SELECT created_at FROM lists WHERE id = ?', (list_id,))
        return created_at

    # завершить СПИСОК и добавить чек

    def complete_list(self, list_id, total_cost):
        self.db.execute('UPDATE lists SET status = 1, total_cost = ? WHERE id = ?', (total_cost, list_id))
        return {"status": "finished"}

    # вычеркнуть все ПРЕДМЕТЫ 1 списка 

    def check_list(self, list_id):
        self.db.execute('UPDATE items SET is_bought = 1 WHERE list_id = ?', (list_id,))
        return {"status": "checked_all"}