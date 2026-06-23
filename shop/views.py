from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Category, Favorite, Product


def get_all_subcategories(category):
    ids = [category.id]
    for child in category.children.filter(is_active=True):
        ids.extend(get_all_subcategories(child))
    return ids


def product_queryset():
    return (
        Product.objects
        .filter(is_active=True)
        .select_related('category')
        .prefetch_related('images', 'sizes')
    )


def home(request):
    products = product_queryset().order_by('-created_at')
    featured_categories = Category.objects.filter(parent=None, is_active=True).order_by('order', 'name')
    sport_categories = Category.objects.filter(parent__slug='sports', is_active=True).order_by('order', 'name')[:8]
    return render(request, 'shop/home.html', {
        'products': products,
        'featured_categories': featured_categories,
        'sport_categories': sport_categories,
    })


def category_products(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug, is_active=True)
    children = category.children.filter(is_active=True).order_by('order', 'name')
    cat_ids = get_all_subcategories(category)
    products = product_queryset().filter(category_id__in=cat_ids).order_by('name')
    return render(request, 'shop/category.html', {
        'category': category,
        'children': children,
        'products': products,
    })


def product_detail(request, product_id):
    product = get_object_or_404(product_queryset(), id=product_id)
    related = product_queryset().filter(category=product.category).exclude(id=product.id)[:4]
    return render(request, 'shop/product_detail.html', {'product': product, 'related': related})


def search(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.none()

    if query:
        products = product_queryset().filter(
            Q(name__icontains=query) |
            Q(brand__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(category__parent__name__icontains=query)
        ).distinct()

    return render(request, 'shop/search.html', {'products': products, 'query': query})


@login_required
def toggle_favorite(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f'«{product.name}» добавлен в избранное.')
    else:
        favorite.delete()
        messages.info(request, f'«{product.name}» удалён из избранного.')
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER') or reverse('home'))
