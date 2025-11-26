# my_tools.py
def calculate_discount(price: float, discount_percent: float) -> dict:
    """Calculates the final price after applying a discount.
    
    Args:
        price: Original price in dollars
        discount_percent: Discount percentage (0-100)
    
    Returns:
        Dictionary with original_price, discount_amount, final_price
    """
    discount_amount = price * (discount_percent / 100)
    final_price = price - discount_amount
    
    return {
        "original_price": price,
        "discount_percent": discount_percent,
        "discount_amount": round(discount_amount, 2),
        "final_price": round(final_price, 2)
    }

def check_inventory(product_id: str) -> dict:
    """Checks inventory status for a product.
    
    Args:
        product_id: Unique product identifier
    
    Returns:
        Dictionary with product_id, in_stock, quantity
    """
    # Simulated inventory check
    return {
        "product_id": product_id,
        "in_stock": True,
        "quantity": 42
    }