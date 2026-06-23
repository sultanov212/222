from .models import Category, Favorite


def categories(request):
    root_categories = (
        Category.objects
        .filter(parent=None, is_active=True)
        .exclude(slug__in=['promotions', 'promo', 'actions', 'akcii', 'media'])
        .prefetch_related('children')
        .order_by('order', 'name')
    )
    return {'categories': root_categories}


def favorites_count(request):
    count = 0
    favorite_ids = set()
    if request.user.is_authenticated:
        qs = Favorite.objects.filter(user=request.user)
        count = qs.count()
        favorite_ids = set(qs.values_list('product_id', flat=True))
    return {'favorites_count': count, 'favorite_ids': favorite_ids}
