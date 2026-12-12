# это бекенд
from database import Database
from repositories.user_repository import UserRepository
from repositories.list_repository import ListRepository
from repositories.item_repository import ItemRepository
from fastapi import FastAPI, HTTPException
import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv

# Настройки берутся из .env локально и из переменных Amvera в облаке.
PROJECT_ROOT = Path(__file__).resolve().parents[1] # поднимаемся от файла на ступень выше
load_dotenv(PROJECT_ROOT / '.env') # как поднялись к .env путем поднятия (проджект рут) читаем файл в котором токены и тп

# Локально база рядом с этим файлом; в Amvera DATABASE_PATH задаётся как /data/database.db.
DB_PATH = os.getenv( # мы успешно поднялись к env и оттуда берем наш пуит по API, а от API он нам дает бд создать в /дата
    'DATABASE_PATH', # либо берем заданный параметр от облака (переменная)
    str(Path(__file__).resolve().with_name('database.db')) # в ином случае создаем / берем файл рядом с main.py
) 

app = FastAPI()
db = Database(DB_PATH)
users = UserRepository(db)
lists = ListRepository(db)
items = ItemRepository(db)

# ИНФО
# 1) Тут присутсвует необходимая валидация данных, не только со стороны бота. 
# 2) Все разделенно на отдельные части.

# ========== создание таблиц (подгрузка для сервера еще)==========

db.init_db() # запускать каждый раз в проге

# ========== работа с юзером ==========

# создать юзера

@app.post('/users') 
def add_user(telegram_id: int, joined_at: str):
    if telegram_id <= 0: # проверка на телеграм id
        return {"status": "error", "message": "telegram_id должен быть положительным"}

    if not joined_at or not joined_at.strip(): # проверка на дату присоединения
        return {"status": "error", "message": "дата регистрации не может быть пустой"}
    
    # проверка есть ли телеграм айди уже или не
    user = users.get_user(telegram_id)
    
    if not user: # если нету то добавляем
        users.add_user(telegram_id, joined_at)
        return {"status": "created"}
    else:
        return {"status": "already_exists"}

# получить юзера

@app.get('/users/{telegram_id}') 
def get_user(telegram_id: int):
    user_data = users.get_user(telegram_id)
    if user_data:
        return {"data": user_data} # требуется [0] тк без них отдадим тепл (то есть со скобками и с запятой). возвращаем дату
    else:
        return {"data": "ошибка!"}

# получить всех юзеров

@app.get('/users') 
def get_users():
    user_data = users.get_all_users()
    if user_data:
        return {"data": user_data}
    else:
        return {"data": []}

# получить все списки юзера

@app.get('/users/{user_id}/lists') 
def get_lists(user_id: int):
    lists_data = users.get_lists(user_id)
    
    if lists_data:
        return lists_data
    else:
        return []

# получить все айтемы юзера

@app.get('/users/{user_id}/items')
def get_user_items(user_id: int):
    # 1. Склеиваем (JOIN) колонку list_id в items с колонкой id в lists
    # 2. ну и тк у нас SELECT мы берем то, где в системе lists по юзер айди совпадает ???

    items_data = users.get_user_items(user_id)

    if items_data:
        return items_data
    else:
        return []

# ========== работа с листами ==========

# добавить список

@app.post('/lists') 
def add_list(user_id: int, name: str, created_at: str, total_cost: int):
    if not name or not name.strip(): # проверка на название списка
        return {"status": "error", "message": "имя списка не может быть пустым"}

    if total_cost < 0: # проверка на стоимость
        return {"status": "error", "message": "чек не может быть отрицательным"}
    
    new_list_id = lists.add_list(user_id, name, created_at, total_cost)
    return {"status": "created", "list_id": new_list_id}  

# получить НАЗВАНИЕ зная АЙДИ ЛИСТА

@app.get('/lists/by_id/{id}') 
def get_list_name(id: int):
    list_name = lists.get_list_name(id)
    
    if list_name:
        return {"list_name": list_name[0]}
    else:
        return {"list_id": None}

# получить ЮЗЕР АЙДИ зная ЛИСТ

@app.get('/lists/user_id/{list_id}')
def get_user_id(list_id: int):
    user_id = lists.get_user_id(list_id)

    if user_id:
        return {"user_id": user_id[0]}  # ✅
    else:
        return {"user_id": None}

# удалить список

@app.delete('/lists/{list_id}') 
def delete_list(list_id: int):
    lists.delete_list(list_id)
    return {"status": "deleted"}

# взять дату создания

@app.get('/lists/{list_id}/created_at') 
def created_at_list(list_id: int):
    created_at = lists.created_at_list(list_id)

    if created_at:
        return {"created_at": created_at[0]}
    else:
        return {"created_at": "неизвестно"}

# завершить и добавить чек

@app.put('/lists/complete/{list_id}') 
def complete_list(list_id: int, total_cost: int):
    if total_cost < 0:
        return {"status": "error", "message": "чек не может быть отрицательным"}
    lists.complete_list(list_id, total_cost)
    return {"status": "finished"}

# вычеркнуть все предметы 1 списка 

@app.put('/lists/items/check/{list_id}')
def check_list(list_id: int):
    lists.check_list(list_id)
    
    return {"status": "checked_all"}

# ========== работа с айтемами ==========

@app.get('/items/{item_id}/list_id')

# получить АЙДИ ЛИСТА ззная АЙДИ АЙТЕМА (привязанного к листу)

def get_list_byitem(item_id: int):
    list_id = items.get_list_byitem(item_id)
    return {"list_id": list_id[0]}

# доб предмет

@app.post('/items')
def add_item(list_id: int, name: str):
    if not name or not name.strip(): # проверка имени
        return {"status": "error", "message": "имя предмета не может быть пустым"}

    if list_id <= 0: # проверка айди
        return {"status": "error", "message": "некорректный list_id"}
    
    items.add_item(list_id, name)
    return {"status": "success"}

# получить айтемы из списка

@app.get('/items') 
def get_items(list_id: int):
    items_data = items.get_items(list_id)

    if items_data:
        return items_data
    else:
        return []

# удалить предмет

@app.delete('/items/{item_id}') 
def del_item(item_id: int):
    items.delete_item(item_id)
    return {"status": "deleted"}

# меняем значаение is_bought

@app.put('/item/check/{item_id}') 
def check_item(item_id: int):
    items.check_item(item_id)
    return {"status": "checked"}  