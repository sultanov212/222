from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.html import mark_safe


def catalog_media_url(filename):
    base = settings.MEDIA_URL.rstrip('/')
    return f'{base}/catalog/{filename}'


CATEGORY_IMAGE_FILES = {
    'men': 'men.jpg',
    'women': 'women.jpg',
    'kids': 'kids.jpg',
    'sports': 'sports.jpg',
    'brands': 'brands.jpg',
    'discounts': 'discounts.jpg',
    'boxing': 'boxing.jpg',
    'mma': 'mma.jpg',
    'running': 'running.jpg',
    'fitness': 'fitness.jpg',
    'cycling': 'cycling.jpg',
    'swimming': 'swimming.jpg',
    'yoga': 'yoga.jpg',
    'tennis': 'tennis.jpg',
}


def category_image_file(slug):
    if slug in CATEGORY_IMAGE_FILES:
        return CATEGORY_IMAGE_FILES[slug]
    if slug.startswith('men-'):
        return 'men.jpg'
    if slug.startswith('women-'):
        return 'women.jpg'
    if slug.startswith('kids-'):
        return 'kids.jpg'
    if slug.startswith('brand-'):
        return 'brands.jpg'
    if slug.startswith('sale-') or slug.startswith('discount'):
        return 'discounts.jpg'
    return 'sports.jpg'


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(unique=True, verbose_name='Слаг (URL)')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name='Родительская категория')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='Обложка')
    order = models.IntegerField(default=0, verbose_name='Порядок')
    is_active = models.BooleanField(default=True, verbose_name='Показывать на сайте')

    def __str__(self):
        if self.parent:
            return f'{self.parent.name} → {self.name}'
        return self.name

    def get_absolute_url(self):
        return reverse('category_products', args=[self.slug])

    @property
    def fallback_image_url(self):
        return catalog_media_url(category_image_file(self.slug))

    @property
    def hero_image_url(self):
        sport_slugs = {'boxing', 'mma', 'running', 'fitness', 'cycling', 'swimming', 'yoga', 'tennis'}
        if self.slug in sport_slugs or self.slug == 'sports':
            return catalog_media_url('product_training.jpg')
        if self.slug.startswith('sale-') or self.slug in {'discounts'}:
            return catalog_media_url('discounts.jpg')
        return catalog_media_url('product_fitness.jpg')

    @property
    def has_children(self):
        return self.children.filter(is_active=True).exists()

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['order', 'name']


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    old_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Старая цена')
    brand = models.CharField(max_length=80, blank=True, verbose_name='Бренд')
    description = models.TextField(blank=True, verbose_name='Описание')
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name='Главное изображение')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    is_active = models.BooleanField(default=True, verbose_name='Показывать на сайте')
    is_new = models.BooleanField(default=False, verbose_name='Новинка')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name='Категория')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product_detail', args=[self.id])

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int((self.old_price - self.price) * 100 / self.old_price)
        return 0

    @property
    def main_image_url(self):
        if self.image:
            return self.image.url
        first_gallery = self.images.first()
        if first_gallery and first_gallery.url:
            return first_gallery.url
        return self.fallback_image_url

    @property
    def fallback_image_url(self):
        if self.category:
            return self.category.fallback_image_url
        return catalog_media_url('product_fitness.jpg')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at', 'name']


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE, verbose_name='Товар')
    image = models.ImageField(upload_to='products/gallery/', blank=True, null=True, verbose_name='Фото')
    external_url = models.URLField(blank=True, verbose_name='Ссылка на фото')
    alt = models.CharField(max_length=160, blank=True, verbose_name='Alt-текст')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    @property
    def url(self):
        if self.image:
            return self.image.url
        if self.order == 2:
            return catalog_media_url('product_fitness.jpg')
        if self.order >= 3:
            return catalog_media_url('product_detail.jpg')
        if self.product.category:
            return self.product.category.fallback_image_url
        return catalog_media_url('product_fitness.jpg')

    def preview(self):
        if self.url:
            return mark_safe(f'<img src="{self.url}" style="width:72px;height:72px;object-fit:cover;border-radius:10px;" />')
        return '—'
    preview.short_description = 'Превью'

    def __str__(self):
        return self.alt or f'Фото {self.product.name}'

    class Meta:
        verbose_name = 'Фото товара'
        verbose_name_plural = 'Фото товара'
        ordering = ['order', 'id']


class ProductSize(models.Model):
    product = models.ForeignKey(Product, related_name='sizes', on_delete=models.CASCADE, verbose_name='Товар')
    name = models.CharField(max_length=20, verbose_name='Размер')
    stock = models.PositiveIntegerField(default=5, verbose_name='Остаток')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    def __str__(self):
        return f'{self.product.name}: {self.name}'

    class Meta:
        verbose_name = 'Размер товара'
        verbose_name_plural = 'Размеры товара'
        ordering = ['order', 'name']
        unique_together = ('product', 'name')


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='favorites', on_delete=models.CASCADE, verbose_name='Пользователь')
    product = models.ForeignKey(Product, related_name='favorited_by', on_delete=models.CASCADE, verbose_name='Товар')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Добавлено')

    def __str__(self):
        return f'{self.user} → {self.product}'

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ('user', 'product')
        ordering = ['-created_at']
