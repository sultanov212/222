from decimal import Decimal
from django.db import migrations


ROOTS = [
    ('Мужчинам', 'men'),
    ('Женщинам', 'women'),
    ('Детям', 'kids'),
    ('Виды спорта', 'sports'),
    ('Бренды', 'brands'),
    ('Скидки', 'discounts'),
]

CHILDREN = {
    'men': [('Футболки', 'men-tshirts'), ('Майки', 'men-tanks'), ('Толстовки', 'men-hoodies'), ('Штаны', 'men-pants'), ('Шорты', 'men-shorts'), ('Кроссовки', 'men-sneakers'), ('Куртки', 'men-jackets'), ('Аксессуары', 'men-accessories')],
    'women': [('Топы', 'women-tops'), ('Футболки', 'women-tshirts'), ('Леггинсы', 'women-leggings'), ('Толстовки', 'women-hoodies'), ('Шорты', 'women-shorts'), ('Кроссовки', 'women-sneakers'), ('Костюмы', 'women-sets'), ('Аксессуары', 'women-accessories')],
    'kids': [('Футболки', 'kids-tshirts'), ('Толстовки', 'kids-hoodies'), ('Штаны', 'kids-pants'), ('Шорты', 'kids-shorts'), ('Кроссовки', 'kids-sneakers'), ('Рюкзаки', 'kids-backpacks'), ('Форма', 'kids-uniform'), ('Защита', 'kids-protection')],
    'sports': [('Бокс', 'boxing'), ('MMA', 'mma'), ('Бег', 'running'), ('Фитнес', 'fitness'), ('Велоспорт', 'cycling'), ('Плавание', 'swimming'), ('Йога', 'yoga'), ('Теннис', 'tennis')],
    'brands': [('Nike', 'brand-nike'), ('Adidas', 'brand-adidas'), ('Puma', 'brand-puma'), ('Under Armour', 'brand-under-armour'), ('Reebok', 'brand-reebok'), ('Asics', 'brand-asics'), ('Venum', 'brand-venum'), ('Everlast', 'brand-everlast')],
    'discounts': [('До -20%', 'sale-20'), ('До -30%', 'sale-30'), ('До -40%', 'sale-40'), ('Аутлет обувь', 'sale-shoes'), ('Аутлет одежда', 'sale-clothes'), ('Комплекты выгоднее', 'sale-sets'), ('Последние размеры', 'sale-last-sizes'), ('Хиты со скидкой', 'sale-bestsellers')],
}

BRANDS = ['Nike', 'Adidas', 'Puma', 'Under Armour', 'Reebok', 'Asics', 'Venum', 'Everlast']
IMAGES = [
    'https://images.unsplash.com/photo-1517963879433-6ad2b056d712?auto=format&fit=crop&w=1000&q=82',
    'https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1000&q=82',
    'https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1000&q=82',
]
SIZE_SETS = {
    'wear': ['XS', 'S', 'M', 'L', 'XL'],
    'shoes': ['39', '40', '41', '42', '43'],
    'kids': ['122', '134', '146', '158'],
    'gear': ['S', 'M', 'L'],
}


def size_set_for(slug):
    if 'sneakers' in slug or 'shoes' in slug:
        return SIZE_SETS['shoes']
    if slug.startswith('kids'):
        return SIZE_SETS['kids']
    if any(word in slug for word in ['boxing', 'mma', 'protection', 'accessories', 'backpacks']):
        return SIZE_SETS['gear']
    return SIZE_SETS['wear']


def seed(apps, schema_editor):
    Category = apps.get_model('shop', 'Category')
    Product = apps.get_model('shop', 'Product')
    ProductImage = apps.get_model('shop', 'ProductImage')
    ProductSize = apps.get_model('shop', 'ProductSize')

    Category.objects.filter(slug__in=['promotions', 'promo', 'actions', 'akcii']).update(is_active=False)

    root_map = {}
    for order, (name, slug) in enumerate(ROOTS, start=1):
        cat, _ = Category.objects.update_or_create(slug=slug, defaults={'name': name, 'parent': None, 'order': order * 10, 'is_active': True})
        root_map[slug] = cat

    child_order = 1
    for root_slug, children in CHILDREN.items():
        for name, slug in children:
            child, _ = Category.objects.update_or_create(slug=slug, defaults={'name': name, 'parent': root_map[root_slug], 'order': child_order, 'is_active': True})
            child_order += 1

            for index in range(1, 4):
                brand = BRANDS[(child_order + index) % len(BRANDS)]
                price = Decimal(1590 + ((child_order + index) % 9) * 430)
                old_price = price + Decimal(900) if root_slug == 'discounts' or index == 3 else None
                product_name = f'{brand} {name} TR-{index}'
                product, _ = Product.objects.update_or_create(
                    name=product_name,
                    category=child,
                    defaults={
                        'brand': brand,
                        'price': price,
                        'old_price': old_price,
                        'description': f'Практичный товар для раздела «{name}»: комфортная посадка, аккуратный внешний вид и материалы для регулярных тренировок.',
                        'is_active': True,
                        'is_new': index == 1,
                    }
                )
                for img_order, url in enumerate(IMAGES, start=1):
                    ProductImage.objects.get_or_create(product=product, external_url=url, defaults={'alt': product.name, 'order': img_order})
                for s_order, size in enumerate(size_set_for(slug), start=1):
                    ProductSize.objects.get_or_create(product=product, name=size, defaults={'stock': 8, 'order': s_order})


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [('shop', '0004_catalog_upgrade')]
    operations = [migrations.RunPython(seed, noop)]
