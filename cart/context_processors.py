def cart_count(request):
    cart = request.session.get('cart', {})
    total_quantity = 0
    for value in cart.values():
        if isinstance(value, dict):
            total_quantity += int(value.get('quantity', 0) or 0)
        else:
            total_quantity += int(value or 0)
    return {'cart_count': total_quantity}
