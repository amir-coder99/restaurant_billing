# restaurant_billing/utils/calculator.py
def calculate_order_totals(order_items, discount_percent):
    """Calculate order totals including GST and discount"""
    subtotal = sum(item['price'] * item['quantity'] for item in order_items)
    discount_amount = subtotal * (discount_percent / 100)
    gst_amount = sum(item['price'] * item['quantity'] * (item['gst'] / 100) for item in order_items)
    total = subtotal - discount_amount + gst_amount
    
    return {
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'gst_amount': gst_amount,
        'total': total
    }