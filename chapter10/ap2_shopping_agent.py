#!/usr/bin/env python3
"""
AP2 Shopping Agent - Chapter 23
Demonstrates shopping agent with Agent Payment Protocol capabilities
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import asyncio
import json

@dataclass
class Product:
    """Product information structure"""
    id: str
    name: str
    price: float
    category: str
    description: str
    merchant_id: str

@dataclass
class CartItem:
    """Shopping cart item structure"""
    product_id: str
    name: str
    price: float
    quantity: int
    subtotal: float

@dataclass
class IntentMandate:
    """Intent mandate for autonomous purchases"""
    user_id: str
    spending_limit: float
    valid_until: str
    authorized_merchants: List[str]
    categories: List[str]
    signature: str
    public_key: str
    created_at: str

class AP2ShoppingAgent:
    """Deterministic AP2 shopping-domain example.

    This is a protocol simulation, not an ADK LLM agent. Wrap these operations
    as ADK function tools when integrating them with a model-driven agent.
    """
    
    def __init__(self, user_id: str):
        self.name = "ap2_shopping_agent"
        self.user_id = user_id
        self.intent_mandate: Optional[IntentMandate] = None
        self.active_cart: Dict[str, Any] = {"items": [], "total": 0.0, "id": None}
        self.purchase_history: List[Dict[str, Any]] = []
        
        # Mock product catalog
        self.product_catalog = {
            "prod_001": Product("prod_001", "Organic Apples", 4.99, "groceries", "Fresh organic apples", "merchant_456"),
            "prod_002": Product("prod_002", "Wireless Headphones", 89.99, "electronics", "Bluetooth headphones", "merchant_789"),
            "prod_003": Product("prod_003", "Coffee Beans", 12.99, "groceries", "Premium coffee beans", "merchant_456"),
            "prod_004": Product("prod_004", "Notebook", 15.99, "office", "Spiral notebook", "merchant_123")
        }
    
    async def set_intent_mandate(self, mandate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Set user's intent mandate for autonomous purchases"""
        try:
            # Verify mandate signature (simplified for demo)
            if self._verify_mandate_signature(mandate_data):
                self.intent_mandate = IntentMandate(**mandate_data)
                
                return {
                    "status": "success",
                    "message": "Intent mandate activated",
                    "mandate_id": mandate_data.get("mandate_id"),
                    "spending_limit": mandate_data["spending_limit"],
                    "valid_until": mandate_data["valid_until"]
                }
            else:
                raise ValueError("Invalid mandate signature")
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to set intent mandate: {str(e)}"
            }
    
    async def search_products(self, query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for products in catalog"""
        results = []
        
        for product in self.product_catalog.values():
            # Simple search logic
            if (query.lower() in product.name.lower() or 
                query.lower() in product.description.lower()):
                
                if category is None or product.category == category:
                    results.append(asdict(product))
        
        return {
            "products": results,
            "query": query,
            "category": category,
            "count": len(results)
        }
    
    async def add_to_cart(self, product_id: str, quantity: int = 1) -> Dict[str, Any]:
        """Add item to shopping cart"""
        if product_id not in self.product_catalog:
            return {
                "status": "error",
                "message": f"Product {product_id} not found"
            }
        
        product = self.product_catalog[product_id]
        
        # Check if item already in cart
        existing_item = None
        for item in self.active_cart["items"]:
            if item["product_id"] == product_id:
                existing_item = item
                break
        
        if existing_item:
            # Update quantity
            existing_item["quantity"] += quantity
            existing_item["subtotal"] = existing_item["price"] * existing_item["quantity"]
        else:
            # Add new item
            cart_item = CartItem(
                product_id=product_id,
                name=product.name,
                price=product.price,
                quantity=quantity,
                subtotal=product.price * quantity
            )
            self.active_cart["items"].append(asdict(cart_item))
        
        # Update cart total
        self.active_cart["total"] = sum(item["subtotal"] for item in self.active_cart["items"])
        self.active_cart["id"] = f"cart_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return {
            "status": "success",
            "cart": self.active_cart,
            "can_auto_purchase": self._can_auto_purchase(),
            "requires_approval": not self._can_auto_purchase()
        }
    
    async def remove_from_cart(self, product_id: str, quantity: Optional[int] = None) -> Dict[str, Any]:
        """Remove item from cart"""
        for i, item in enumerate(self.active_cart["items"]):
            if item["product_id"] == product_id:
                if quantity is None or quantity >= item["quantity"]:
                    # Remove entire item
                    self.active_cart["items"].pop(i)
                else:
                    # Reduce quantity
                    item["quantity"] -= quantity
                    item["subtotal"] = item["price"] * item["quantity"]
                
                # Update total
                self.active_cart["total"] = sum(item["subtotal"] for item in self.active_cart["items"])
                
                return {
                    "status": "success",
                    "cart": self.active_cart,
                    "message": f"Updated {product_id} in cart"
                }
        
        return {
            "status": "error",
            "message": f"Product {product_id} not found in cart"
        }
    
    async def get_cart_summary(self) -> Dict[str, Any]:
        """Get current cart summary"""
        return {
            "cart": self.active_cart,
            "item_count": len(self.active_cart["items"]),
            "total_amount": self.active_cart["total"],
            "can_auto_purchase": self._can_auto_purchase(),
            "intent_mandate_active": self.intent_mandate is not None
        }
    
    async def prepare_payment(self, payment_type: str = "auto") -> Dict[str, Any]:
        """Prepare payment credentials for checkout"""
        if not self.active_cart["items"]:
            return {
                "status": "error",
                "message": "Cart is empty"
            }
        
        if payment_type == "auto" and self._can_auto_purchase():
            # Prepare for autonomous payment
            return {
                "type": "autonomous",
                "intent_mandate": asdict(self.intent_mandate),
                "cart_data": self.active_cart,
                "authorization": "intent_mandate",
                "requires_user_approval": False
            }
        else:
            # Prepare for human-present payment
            return {
                "type": "human_present",
                "cart_data": self.active_cart,
                "authorization": "user_signature_required",
                "requires_user_approval": True,
                "approval_url": f"/approve-payment/{self.active_cart['id']}"
            }
    
    async def process_autonomous_purchase(self) -> Dict[str, Any]:
        """Process autonomous purchase using intent mandate"""
        if not self._can_auto_purchase():
            return {
                "status": "error",
                "message": "Autonomous purchase not authorized"
            }
        
        # Simulate payment processing
        transaction_id = f"txn_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Record purchase
        purchase_record = {
            "transaction_id": transaction_id,
            "cart": self.active_cart.copy(),
            "payment_type": "autonomous",
            "intent_mandate_id": getattr(self.intent_mandate, 'mandate_id', 'default'),
            "timestamp": datetime.utcnow().isoformat(),
            "status": "completed"
        }
        
        self.purchase_history.append(purchase_record)
        
        # Update intent mandate usage (simplified)
        if self.intent_mandate:
            self.intent_mandate.spending_limit -= self.active_cart["total"]
        
        # Clear cart
        self.active_cart = {"items": [], "total": 0.0, "id": None}
        
        return {
            "status": "success",
            "transaction_id": transaction_id,
            "message": "Autonomous purchase completed",
            "purchase_record": purchase_record
        }
    
    async def get_purchase_history(self) -> Dict[str, Any]:
        """Get user's purchase history"""
        return {
            "user_id": self.user_id,
            "total_purchases": len(self.purchase_history),
            "total_spent": sum(p["cart"]["total"] for p in self.purchase_history),
            "purchases": self.purchase_history
        }
    
    async def get_spending_insights(self) -> Dict[str, Any]:
        """Get spending insights and recommendations"""
        if not self.purchase_history:
            return {
                "message": "No purchase history available",
                "recommendations": []
            }
        
        # Analyze spending patterns
        category_spending = {}
        merchant_spending = {}
        
        for purchase in self.purchase_history:
            for item in purchase["cart"]["items"]:
                product = self.product_catalog.get(item["product_id"])
                if product:
                    category = product.category
                    merchant = product.merchant_id
                    
                    category_spending[category] = category_spending.get(category, 0) + item["subtotal"]
                    merchant_spending[merchant] = merchant_spending.get(merchant, 0) + item["subtotal"]
        
        # Generate recommendations
        recommendations = []
        
        # Top category
        if category_spending:
            top_category = max(category_spending, key=category_spending.get)
            recommendations.append(f"You spend most on {top_category} (${category_spending[top_category]:.2f})")
        
        # Spending limit usage
        if self.intent_mandate:
            remaining_limit = self.intent_mandate.spending_limit
            if remaining_limit < 50:
                recommendations.append("Your spending limit is running low - consider increasing it")
        
        return {
            "category_spending": category_spending,
            "merchant_spending": merchant_spending,
            "recommendations": recommendations,
            "total_spent": sum(category_spending.values())
        }
    
    def _can_auto_purchase(self) -> bool:
        """Check if current cart can be auto-purchased under intent mandate"""
        if not self.intent_mandate or not self.active_cart["items"]:
            return False
        
        # Check if mandate is still valid
        valid_until = datetime.fromisoformat(self.intent_mandate.valid_until)
        if datetime.utcnow() > valid_until:
            return False
        
        # Check spending limit
        if self.active_cart["total"] > self.intent_mandate.spending_limit:
            return False
        
        # Check merchant authorization
        cart_merchants = set()
        for item in self.active_cart["items"]:
            product = self.product_catalog.get(item["product_id"])
            if product:
                cart_merchants.add(product.merchant_id)
        
        authorized_merchants = set(self.intent_mandate.authorized_merchants)
        if not cart_merchants.issubset(authorized_merchants):
            return False
        
        # Check category authorization
        cart_categories = set()
        for item in self.active_cart["items"]:
            product = self.product_catalog.get(item["product_id"])
            if product:
                cart_categories.add(product.category)
        
        authorized_categories = set(self.intent_mandate.categories)
        if not cart_categories.issubset(authorized_categories):
            return False
        
        return True
    
    def _verify_mandate_signature(self, mandate_data: Dict[str, Any]) -> bool:
        """Verify mandate signature (simplified for demo)"""
        # In real implementation, this would verify cryptographic signature
        required_fields = ["user_id", "spending_limit", "valid_until", "signature"]
        return all(field in mandate_data for field in required_fields)

async def main():
    """Demonstrate AP2 shopping agent capabilities"""
    print("AP2 Shopping Agent Demo")
    print("=" * 30)
    
    # Create shopping agent
    agent = AP2ShoppingAgent("user123")
    
    print("\n1. Setting up Intent Mandate...")
    
    # Set up intent mandate
    mandate_result = await agent.set_intent_mandate({
        "user_id": "user123",
        "spending_limit": 200.0,
        "valid_until": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "authorized_merchants": ["merchant_456", "merchant_789"],
        "categories": ["groceries", "electronics"],
        "signature": "demo_signature_123",
        "public_key": "demo_public_key",
        "created_at": datetime.utcnow().isoformat()
    })
    
    print(f"Mandate Result: {mandate_result}")
    
    print("\n2. Searching for Products...")
    
    # Search for products
    search_results = await agent.search_products("coffee", "groceries")
    print(f"Search Results: {search_results}")
    
    print("\n3. Adding Items to Cart...")
    
    # Add items to cart
    cart_result1 = await agent.add_to_cart("prod_001", 2)  # Apples
    print(f"Added apples: {cart_result1['status']}")
    
    cart_result2 = await agent.add_to_cart("prod_003", 1)  # Coffee
    print(f"Added coffee: {cart_result2['status']}")
    
    # Get cart summary
    cart_summary = await agent.get_cart_summary()
    print(f"Cart Summary: {cart_summary}")
    
    print("\n4. Preparing Payment...")
    
    # Prepare payment
    payment_prep = await agent.prepare_payment("auto")
    print(f"Payment Preparation: {payment_prep}")
    
    print("\n5. Processing Autonomous Purchase...")
    
    # Process autonomous purchase
    if payment_prep["type"] == "autonomous":
        purchase_result = await agent.process_autonomous_purchase()
        print(f"Purchase Result: {purchase_result}")
    
    print("\n6. Purchase History and Insights...")
    
    # Get purchase history
    history = await agent.get_purchase_history()
    print(f"Purchase History: {history}")
    
    # Get spending insights
    insights = await agent.get_spending_insights()
    print(f"Spending Insights: {insights}")
    
    print("\n7. Testing Non-Autonomous Purchase...")
    
    # Add expensive item that requires approval
    await agent.add_to_cart("prod_002", 1)  # Expensive headphones
    
    payment_prep2 = await agent.prepare_payment("auto")
    print(f"Expensive Item Payment Prep: {payment_prep2}")

if __name__ == "__main__":
    asyncio.run(main())
