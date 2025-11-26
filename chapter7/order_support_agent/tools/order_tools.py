# tools/order_tools.py
"""Order management tools for customer support agents."""

def lookup_order_status(order_id: str) -> dict:
    """Fetches the current status of a customer's order using its ID.
    
    Use this tool ONLY when a user explicitly asks for the status of
    a specific order and provides the order ID. Do not use it for
    general inquiries.
    
    Args:
        order_id: The unique identifier of the order to look up.
                  Format: ORD-XXXXXXXX (e.g., ORD-12345678)
    
    Returns:
        A dictionary indicating the outcome.
        On success, status is 'success' and includes an 'order' dictionary.
        On failure, status is 'error' and includes an 'error_message'.
        
        Example success: 
        {'status': 'success', 'order': {'state': 'shipped', 'tracking_number': '1Z9...'}}
        
        Example error: 
        {'status': 'error', 'error_message': 'Order ID not found.'}
    """
    # Simulate database lookup
    mock_orders = {
        "ORD-12345678": {
            "state": "shipped",
            "tracking_number": "1Z999AA1234567890",
            "estimated_delivery": "2025-10-15",
            "items": ["Laptop", "Mouse"]
        },
        "ORD-87654321": {
            "state": "processing",
            "tracking_number": None,
            "estimated_delivery": "2025-10-14",
            "items": ["Keyboard"]
        }
    }
    
    # Validate order ID format
    if not order_id.startswith("ORD-") or len(order_id) != 12:
        return {
            "status": "error",
            "error_message": "Invalid order ID format. Expected: ORD-XXXXXXXX"
        }
    
    # Look up order
    if order_details := mock_orders.get(order_id):
        return {
            "status": "success",
            "order": {
                "order_id": order_id,
                "state": order_details["state"],
                "tracking_number": order_details["tracking_number"],
                "estimated_delivery": order_details["estimated_delivery"],
                "items": order_details["items"]
            }
        }
    else:
        return {
            "status": "error", 
            "error_message": f"Order ID {order_id} not found in our system."
        }