from database import Database

class ItemRepository:
    # соединиться с БД + создать пульт управления типо
    def __init__(self, db):
        self.db = db

    # добавить список по предмету

    def get_list_byitem(self, item_id):
        list_id = self.db.fetchone('SELECT list_id FROM items WHERE id = ?', (item_id,))
        return list_id

    # добавить предмет

    def add_item(self, list_id, name):
        search = self.db.fetchone('SELECT id FROM lists WHERE id = ?', (list_id,))
        if not search:
            return {"status": "error", "message": "список не найден"}

        self.db.execute('INSERT INTO items (list_id, name) VALUES (?, ?)', (list_id, name))
        return {"status": "success"}

    # взять предметы из списка

    def get_items(self, list_id):
        items = self.db.fetchall('SElECT * FROM items WHERE list_id = ?', (list_id,))
        return items

    # удалить предмет

    def delete_item(self, item_id):
        self.db.execute('DELETE FROM items WHERE id = ?', (item_id,))

    # поменять значения is_bought

    def check_item(self, item_id):
        # получили какой сейчас current
        current = self.db.fetchone('SELECT is_bought FROM items WHERE id = ?', (item_id,))

        if current:
            if current[0] == 0: # ТОГГЛ. если 0, то 1. 
                new_status = 1
            else: # если там 1, то надо 0
                new_status = 0
            self.db.execute('UPDATE items SET is_bought = ? WHERE id = ?', (new_status, item_id))