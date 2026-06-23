from django.shortcuts import get_object_or_404, redirect, render

from shop.models import Product

from .forms import OrderCreateForm
from .models import Order, OrderItem


def get_cart_items(cart):
    cart_items = []
    total = 0

    for item_key, value in cart.items():
        if isinstance(value, dict):
            product_id = int(value.get('product_id') or str(item_key).split(':')[0])
            quantity = int(value.get('quantity', 1))
            size = value.get('size', '')
        else:
            product_id = int(str(item_key).split(':')[0])
            quantity = int(value)
            size = ''
        product = Product.objects.get(id=product_id)
        subtotal = product.price * quantity
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'size': size,
            'subtotal': subtotal,
        })

    return cart_items, total


def order_create(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart_detail')

    cart_items, total = get_cart_items(cart)

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total = total
            order.save()

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['product'].price,
                    quantity=item['quantity'],
                    size=item.get('size', ''),
                )

            request.session['cart'] = {}
            return redirect('order_created', order_id=order.id)
    else:
        form = OrderCreateForm()

    return render(request, 'orders/create.html', {
        'form': form,
        'cart_items': cart_items,
        'total': total,
    })


def order_created(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'orders/created.html', {'order': order})
