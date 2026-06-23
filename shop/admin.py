from django.contrib import admin
from django.utils.html import mark_safe

from .models import Category, Favorite, Product, ProductImage, ProductSize


class CategoryInline(admin.TabularInline):
    model = Category
    fk_name = 'parent'
    extra = 0
    fields = ('name', 'slug', 'order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('full_path', 'parent', 'order', 'is_active', 'slug')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'parent')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ('parent',)
    inlines = [CategoryInline]
    fieldsets = (
        ('Основное', {'fields': ('name', 'slug', 'parent', 'order', 'is_active')}),
        ('Визуал', {'fields': ('image',)}),
    )

    def full_path(self, obj):
        return str(obj)
    full_path.short_description = 'Полный путь'


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('preview', 'image', 'external_url', 'alt', 'order')
    readonly_fields = ('preview',)


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 4
    fields = ('name', 'stock', 'order')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('thumb', 'name', 'brand', 'price', 'old_price', 'discount_admin', 'category', 'is_active', 'is_new', 'created_at')
    list_editable = ('price', 'old_price', 'is_active', 'is_new')
    list_filter = ('is_active', 'is_new', 'brand', 'category')
    search_fields = ('name', 'brand', 'description', 'category__name')
    autocomplete_fields = ('category',)
    inlines = [ProductImageInline, ProductSizeInline]
    save_on_top = True
    fieldsets = (
        ('Карточка товара', {'fields': ('name', 'category', 'brand', 'description')}),
        ('Цена и статус', {'fields': ('price', 'old_price', 'is_new', 'is_active')}),
        ('Главная картинка', {'fields': ('image',)}),
    )

    def thumb(self, obj):
        if obj.main_image_url:
            return mark_safe(f'<img src="{obj.main_image_url}" style="width:56px;height:56px;object-fit:cover;border-radius:10px;" />')
        return '—'
    thumb.short_description = 'Фото'

    def discount_admin(self, obj):
        percent = obj.discount_percent
        return f'-{percent}%' if percent else '—'
    discount_admin.short_description = 'Скидка'


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    search_fields = ('user__username', 'product__name')
    autocomplete_fields = ('user', 'product')
