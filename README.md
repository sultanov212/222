# TRIUMPH

Интернет-магазин спортивных товаров на Django.

## Запуск

```bash
python -m venv .venv
```

Windows:

```bat
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## База данных

По умолчанию используется SQLite, файл `db.sqlite3`. Для подключения PostgreSQL задаются переменные `DB_ENGINE=postgresql`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` и `POSTGRES_PORT`.

## Резервное копирование

```bash
python manage.py backup_project
```

Команда создаёт в папке `backups` отдельный каталог с датой и временем. В него сохраняются база `db.sqlite3`, папка `media` и файл с результатами проверки.

Для восстановления нужно остановить сервер, заменить рабочий `db.sqlite3` и папку `media` файлами из выбранной резервной копии, затем снова запустить проект.


