import hashlib
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from orders.models import Order
from shop.models import Category, Product


class Command(BaseCommand):
    help = 'Создаёт резервную копию базы данных и папки media.'

    def handle(self, *args, **options):
        database = settings.DATABASES['default']
        if database['ENGINE'] != 'django.db.backends.sqlite3':
            raise CommandError('Команда поддерживает текущую базу SQLite.')

        source_database = Path(database['NAME'])
        if not source_database.exists():
            raise CommandError(f'Файл базы данных не найден: {source_database}')

        backup_root = Path(settings.BASE_DIR) / 'backups'
        backup_dir = self._create_backup_directory(backup_root)
        database_copy = backup_dir / 'db.sqlite3'

        self._backup_database(source_database, database_copy)
        self._backup_media(backup_dir)
        self._write_info(backup_dir, database_copy)

        self.stdout.write(self.style.SUCCESS(f'Резервная копия создана: {backup_dir}'))

    @staticmethod
    def _create_backup_directory(backup_root):
        backup_root.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        backup_dir = backup_root / timestamp
        number = 1
        while backup_dir.exists():
            backup_dir = backup_root / f'{timestamp}_{number}'
            number += 1
        backup_dir.mkdir()
        return backup_dir

    @staticmethod
    def _backup_database(source_database, database_copy):
        with sqlite3.connect(source_database) as source:
            with sqlite3.connect(database_copy) as target:
                source.backup(target)
                result = target.execute('PRAGMA integrity_check').fetchone()[0]
        if result != 'ok':
            raise CommandError('Не удалось проверить целостность резервной базы данных.')

    @staticmethod
    def _backup_media(backup_dir):
        media_root = Path(settings.MEDIA_ROOT)
        if media_root.exists():
            shutil.copytree(media_root, backup_dir / 'media')

    @staticmethod
    def _write_info(backup_dir, database_copy):
        digest = hashlib.sha256(database_copy.read_bytes()).hexdigest()
        lines = [
            f'Дата создания: {datetime.now():%d.%m.%Y %H:%M:%S}',
            'База данных: SQLite',
            f'Категорий: {Category.objects.count()}',
            f'Товаров: {Product.objects.count()}',
            f'Пользователей: {get_user_model().objects.count()}',
            f'Заказов: {Order.objects.count()}',
            f'SHA-256: {digest}',
        ]
        (backup_dir / 'backup_info.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
