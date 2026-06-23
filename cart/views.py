from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from shop.models import Product


def _cart_key(product_id, size=''):
    return f'{product_id}:{size or "one-size"}'


def _parse_cart_item(key, value):
    if isinstance(value, dict):
        product_id = int(value.get('product_id') or key.split(':')[0])
        size = value.get('size', '')
        quantity = int(value.get('quantity', 1))
    else:
        product_id = int(str(key).split(':')[0])
        size = ''
        quantity = int(value)
    return product_id, size, quantity


def cart_detail(request):
    cart = request.session.get('cart', {})
    items = []
    total = Decimal('0')

    for item_key, value in cart.items():
        product_id, size, quantity = _parse_cart_item(item_key, value)
        product = get_object_or_404(Product, id=product_id, is_active=True)
        subtotal = product.price * quantity
        total += subtotal
        items.append({
            'key': item_key,
            'product': product,
            'size': size if size != 'one-size' else '',
            'quantity': quantity,
            'subtotal': subtotal,
        })

    return render(request, 'cart/cart.html', {'items': items, 'total': total})


def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    size = request.POST.get('size', '').strip()
    quantity = max(1, int(request.POST.get('quantity', 1) or 1))
    cart = request.session.get('cart', {})
    key = _cart_key(product_id, size)
    current_quantity = int(cart.get(key, {}).get('quantity', 0)) if isinstance(cart.get(key), dict) else int(cart.get(key, 0) or 0)
    cart[key] = {
        'product_id': product.id,
        'size': size,
        'quantity': current_quantity + quantity,
    }
    request.session['cart'] = cart
    request.session.modified = True
    messages.success(request, f'«{product.name}» добавлен в корзину.')
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER') or 'cart_detail')


def cart_remove(request, item_key):
    cart = request.session.get('cart', {})
    if item_key in cart:
        del cart[item_key]
        request.session['cart'] = cart
        request.session.modified = True
        messages.info(request, 'Товар удалён из корзины.')
    return redirect('cart_detail')
