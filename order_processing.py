DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21

COUPON_RULES = {
    "SAVE10": {"type": "percentage", "value": 0.10},
    "SAVE20": {"type": "tiered", "threshold": 200, "high_rate": 0.20, "low_rate": 0.05},
    "VIP": {"type": "fixed", "value": 50, "min_threshold": 100, "fallback": 10}
}


def parse_request(request):
    user_id = request.get("user_id")
    items = request.get("items")
    coupon = request.get("coupon")
    currency = request.get("currency")
    return user_id, items, coupon, currency


def validate_required_fields(user_id, items):
    if user_id is None:
        raise ValueError("user_id is required")
    if items is None:
        raise ValueError("items is required")


def validate_items_structure(items):
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    if not items:
        raise ValueError("items must not be empty")


def validate_item_fields(item):
    if "price" not in item or "qty" not in item:
        raise ValueError("item must have price and qty")
    if item["price"] <= 0:
        raise ValueError("price must be positive")
    if item["qty"] <= 0:
        raise ValueError("qty must be positive")


def calculate_subtotal(items):
    return sum(item["price"] * item["qty"] for item in items)


def calculate_discount(coupon, subtotal):
    if not coupon:
        return 0
    
    if coupon not in COUPON_RULES:
        raise ValueError("unknown coupon")
    
    rule = COUPON_RULES[coupon]
    
    if rule["type"] == "percentage":
        return int(subtotal * rule["value"])
    
    elif rule["type"] == "tiered":
        if subtotal >= rule["threshold"]:
            return int(subtotal * rule["high_rate"])
        return int(subtotal * rule["low_rate"])
    
    elif rule["type"] == "fixed":
        if subtotal >= rule["min_threshold"]:
            return rule["value"]
        return rule["fallback"]
    
    return 0


def apply_tax(amount):
    return int(amount * TAX_RATE)


def create_order_id(user_id, items_count):
    return f"{user_id}-{items_count}-X"


def process_checkout(request):
    user_id, items, coupon, currency = parse_request(request)
    
    validate_required_fields(user_id, items)
    
    if currency is None:
        currency = DEFAULT_CURRENCY
    
    validate_items_structure(items)
    for item in items:
        validate_item_fields(item)
    
    subtotal = calculate_subtotal(items)
    discount = calculate_discount(coupon, subtotal)
    
    total_after_discount = subtotal - discount
    if total_after_discount < 0:
        total_after_discount = 0
    
    tax = apply_tax(total_after_discount)
    total = total_after_discount + tax
    
    return {
        "order_id": create_order_id(user_id, len(items)),
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }
