ITEM_PRICE = 19.99

def compute_total(qty):
    subtotal = ITEM_PRICE * qty
    tax = subtotal * 0.07
    shipping = 5.0 if subtotal < 50 else 0.0
    total = round(subtotal + tax + shipping, 2)
    return {'qty': qty, 'subtotal': round(subtotal,2), 'tax': round(tax,2), 'shipping': shipping, 'total': total}
