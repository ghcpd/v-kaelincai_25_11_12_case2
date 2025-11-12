def cart_total(cart):
    return round(sum(item['unit_price'] * item['quantity'] for item in cart['items']), 2)


def validate_quantity(q):
    if not isinstance(q, int):
        return False
    if q < 1 or q > 9999:
        return False
    return True
