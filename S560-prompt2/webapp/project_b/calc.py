def compute_total(items):
    total = 0.0
    invalid = []
    for i in items:
        qty = int(i.get('qty', 0))
        if qty < 1 or qty > 99:
            invalid.append({'id': i.get('id'), 'qty': qty})
            qty = max(1, min(99, qty))
        total += float(i.get('price', 0)) * qty
    return round(total, 2), invalid
