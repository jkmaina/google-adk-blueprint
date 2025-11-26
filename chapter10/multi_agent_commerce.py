#!/usr/bin/env python3
"""
Multi-Agent Commerce - Chapter 10
Demonstrates A2A + AP2 integration for complex commerce scenarios
"""

import asyncio
from typing import Dict, Any, List
from datetime import datetime
from adk import Agent, RemoteA2aAgent
from ap2_shopping_agent import AP2ShoppingAgent
from credential_manager import CredentialManager

class AP2MerchantAgent(Agent):
    """Merchant agent with AP2 payment capabilities"""
    
    def __init__(self, merchant_id: str, merchant_name: str):
        super().__init__(
            name=f"ap2_merchant_{merchant_id}",
            description=f"AP2-enabled merchant agent for {merchant_name}"
        )
        self.merchant_id = merchant_id
        self.merchant_name = merchant_name
        self.credential_manager = CredentialManager()
        self.inventory = self._initialize_inventory()
        self.orders = []
    
    def _initialize_inventory(self) -> Dict[str, Dict[str, Any]]:
        """Initialize merchant inventory"""
        if self.merchant_id == "merchant_456":
            return {
                "prod_001": {"name": "Organic Apples", "price": 4.99, "stock": 100, "category": "groceries"},
                "prod_003": {"name": "Premium Coffee", "price": 12.99, "stock": 50, "category": "groceries"},
                "prod_005": {"name": "Organic Bread", "price": 3.99, "stock": 25, "category": "groceries"}
            }
        elif self.merchant_id == "merchant_789":
            return {
                "prod_002": {"name": "Wireless Headphones", "price": 89.99, "stock": 20, "category": "electronics"},
                "prod_006": {"name": "Smartphone Case", "price": 24.99, "stock": 30, "category": "electronics"},
                "prod_007": {"name": "USB Cable", "price": 9.99, "stock": 50, "category": "electronics"}
            }
        else:
            return {}
    
    async def get_product_catalog(self) -> Dict[str, Any]:
        """Return merchant's product catalog"""
        return {
            "merchant_id": self.merchant_id,
            "merchant_name": self.merchant_name,
            "products": self.inventory,
            "payment_methods": ["ap2_human_present", "ap2_autonomous"],
            "capabilities": ["a2a_integration", "ap2_payments", "real_time_inventory"]
        }
    
    async def check_product_availability(self, product_ids: List[str]) -> Dict[str, Any]:
        """Check availability of requested products"""
        availability = {}
        
        for product_id in product_ids:
            if product_id in self.inventory:
                product = self.inventory[product_id]
                availability[product_id] = {
                    "available": product["stock"] > 0,
                    "stock": product["stock"],
                    "price": product["price"],
                    "name": product["name"]
                }
            else:
                availability[product_id] = {
                    "available": False,
                    "reason": "Product not found"
                }
        
        return {
            "merchant_id": self.merchant_id,
            "availability": availability,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def process_ap2_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process order with AP2 payment"""
        
        order_id = f"order_{self.merchant_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        try:
            # 1. Validate order items
            validation_result = await self._validate_order_items(order_data["items"])
            
            if not validation_result["valid"]:
                return {
                    "status": "rejected",
                    "reason": validation_result["reason"],
                    "order_id": order_id
                }
            
            # 2. Process AP2 payment based on type
            payment_result = await self._process_ap2_payment(order_data)
            
            if payment_result["status"] != "approved":
                return {
                    "status": "payment_failed",
                    "reason": payment_result.get("reason", "Payment declined"),
                    "order_id": order_id,
                    "payment_details": payment_result
                }
            
            # 3. Reserve inventory
            reservation_result = await self._reserve_inventory(order_data["items"])
            
            # 4. Create order record
            order_record = {
                "order_id": order_id,
                "merchant_id": self.merchant_id,
                "customer_id": order_data.get("customer_id"),
                "items": order_data["items"],
                "total_amount": order_data["total_amount"],
                "payment_type": order_data["payment_type"],
                "payment_result": payment_result,
                "status": "confirmed",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.orders.append(order_record)
            
            return {
                "status": "confirmed",
                "order_id": order_id,
                "transaction_id": payment_result["transaction_id"],
                "estimated_delivery": "2-3 business days",
                "order_record": order_record
            }
            
        except Exception as e:
            return {
                "status": "error",
                "reason": f"Order processing failed: {str(e)}",
                "order_id": order_id
            }
    
    async def _validate_order_items(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate order items against inventory"""
        
        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]
            
            if product_id not in self.inventory:
                return {
                    "valid": False,
                    "reason": f"Product {product_id} not available from this merchant"
                }
            
            if self.inventory[product_id]["stock"] < quantity:
                return {
                    "valid": False,
                    "reason": f"Insufficient stock for {product_id}"
                }
        
        return {"valid": True}
    
    async def _process_ap2_payment(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process AP2 payment (simplified simulation)"""
        
        payment_type = order_data["payment_type"]
        
        if payment_type == "autonomous":
            # Verify intent mandate
            intent_mandate = order_data.get("intent_mandate")
            if not intent_mandate:
                return {
                    "status": "declined",
                    "reason": "Intent mandate required for autonomous payment"
                }
            
            # Simulate autonomous payment processing
            return {
                "status": "approved",
                "transaction_id": f"auto_txn_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "payment_method": "ap2_autonomous",
                "mandate_id": intent_mandate.get("mandate_id")
            }
            
        elif payment_type == "human_present":
            # Verify cart mandate
            cart_mandate = order_data.get("cart_mandate")
            if not cart_mandate:
                return {
                    "status": "declined",
                    "reason": "Cart mandate required for human-present payment"
                }
            
            # Simulate human-present payment processing
            return {
                "status": "approved",
                "transaction_id": f"human_txn_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "payment_method": "ap2_human_present",
                "cart_id": cart_mandate.get("cart_id")
            }
        
        else:
            return {
                "status": "declined",
                "reason": f"Unsupported payment type: {payment_type}"
            }
    
    async def _reserve_inventory(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Reserve inventory for confirmed order"""
        
        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]
            
            if product_id in self.inventory:
                self.inventory[product_id]["stock"] -= quantity
        
        return {"status": "reserved"}

class CommerceOrchestrator(Agent):
    """Orchestrates multi-agent commerce transactions"""
    
    def __init__(self):
        super().__init__(
            name="commerce_orchestrator",
            description="Orchestrates complex multi-agent commerce scenarios"
        )
        self.shopping_agent = AP2ShoppingAgent("user123")
        self.credential_manager = CredentialManager()
        
        # Initialize merchant agents
        self.merchants = {
            "merchant_456": AP2MerchantAgent("merchant_456", "Fresh Foods Market"),
            "merchant_789": AP2MerchantAgent("merchant_789", "Tech Gadgets Store")
        }
    
    async def discover_products(self, search_query: str) -> Dict[str, Any]:
        """Discover products across multiple merchants"""
        
        print(f"Discovering products for: '{search_query}'")
        
        all_products = {}
        merchant_catalogs = {}
        
        # Query all merchants
        for merchant_id, merchant_agent in self.merchants.items():
            catalog = await merchant_agent.get_product_catalog()
            merchant_catalogs[merchant_id] = catalog
            
            # Search products
            for product_id, product in catalog["products"].items():
                if (search_query.lower() in product["name"].lower() or
                    search_query.lower() in product["category"].lower()):
                    
                    all_products[product_id] = {
                        **product,
                        "product_id": product_id,
                        "merchant_id": merchant_id,
                        "merchant_name": catalog["merchant_name"]
                    }
        
        return {
            "query": search_query,
            "products_found": len(all_products),
            "products": all_products,
            "merchants_searched": list(self.merchants.keys())
        }
    
    async def execute_multi_merchant_purchase(self, shopping_list: List[Dict[str, Any]], 
                                           payment_preference: str = "autonomous") -> Dict[str, Any]:
        """Execute purchase across multiple merchants"""
        
        print(f"Executing multi-merchant purchase with {len(shopping_list)} items")
        
        # 1. Set up intent mandate for autonomous purchases
        if payment_preference == "autonomous":
            intent_mandate = self.credential_manager.create_intent_mandate(
                user_id="user123",
                constraints={
                    "spending_limit": 500.0,
                    "merchants": list(self.merchants.keys()),
                    "categories": ["groceries", "electronics"],
                    "max_transaction_amount": 200.0,
                    "daily_limit": 300.0
                }
            )
            
            await self.shopping_agent.set_intent_mandate(intent_mandate.__dict__)
        
        # 2. Group items by merchant
        merchant_orders = {}
        
        for item in shopping_list:
            product_id = item["product_id"]
            quantity = item["quantity"]
            
            # Find which merchant has this product
            merchant_id = None
            for mid, merchant in self.merchants.items():
                if product_id in merchant.inventory:
                    merchant_id = mid
                    break
            
            if merchant_id:
                if merchant_id not in merchant_orders:
                    merchant_orders[merchant_id] = {"items": [], "total": 0.0}
                
                product_info = self.merchants[merchant_id].inventory[product_id]
                item_total = product_info["price"] * quantity
                
                merchant_orders[merchant_id]["items"].append({
                    "product_id": product_id,
                    "name": product_info["name"],
                    "price": product_info["price"],
                    "quantity": quantity,
                    "subtotal": item_total
                })
                
                merchant_orders[merchant_id]["total"] += item_total
        
        # 3. Process orders with each merchant
        order_results = {}
        
        for merchant_id, order_data in merchant_orders.items():
            print(f"\nProcessing order with {self.merchants[merchant_id].merchant_name}")
            print(f"Items: {len(order_data['items'])}, Total: ${order_data['total']:.2f}")
            
            # Prepare order data
            order_request = {
                "customer_id": "user123",
                "items": order_data["items"],
                "total_amount": order_data["total"],
                "payment_type": payment_preference
            }
            
            # Add payment credentials based on type
            if payment_preference == "autonomous":
                order_request["intent_mandate"] = intent_mandate.__dict__
            elif payment_preference == "human_present":
                # Simulate user approval for this merchant's cart
                cart_mandate = self.credential_manager.create_cart_mandate(
                    cart_data={
                        "id": f"cart_{merchant_id}_{datetime.now().strftime('%H%M%S')}",
                        "user_id": "user123",
                        "items": order_data["items"],
                        "total": order_data["total"],
                        "merchant_id": merchant_id
                    },
                    user_signature="user_signature_multi_merchant"
                )
                order_request["cart_mandate"] = cart_mandate.__dict__
            
            # Process order
            result = await self.merchants[merchant_id].process_ap2_order(order_request)
            order_results[merchant_id] = result
            
            print(f"Order result: {result['status']}")
        
        # 4. Compile final result
        successful_orders = [r for r in order_results.values() if r["status"] == "confirmed"]
        total_amount = sum(order_data["total"] for order_data in merchant_orders.values())
        
        return {
            "status": "completed" if len(successful_orders) == len(merchant_orders) else "partial",
            "total_merchants": len(merchant_orders),
            "successful_orders": len(successful_orders),
            "total_amount": total_amount,
            "order_results": order_results,
            "payment_preference": payment_preference
        }
    
    async def get_commerce_analytics(self) -> Dict[str, Any]:
        """Get analytics across all merchants"""
        
        analytics = {
            "total_merchants": len(self.merchants),
            "merchant_performance": {},
            "product_categories": set(),
            "total_orders": 0,
            "total_revenue": 0.0
        }
        
        for merchant_id, merchant in self.merchants.items():
            merchant_orders = len(merchant.orders)
            merchant_revenue = sum(order["total_amount"] for order in merchant.orders)
            
            analytics["merchant_performance"][merchant_id] = {
                "name": merchant.merchant_name,
                "orders": merchant_orders,
                "revenue": merchant_revenue,
                "products": len(merchant.inventory)
            }
            
            analytics["total_orders"] += merchant_orders
            analytics["total_revenue"] += merchant_revenue
            
            # Collect categories
            for product in merchant.inventory.values():
                analytics["product_categories"].add(product["category"])
        
        analytics["product_categories"] = list(analytics["product_categories"])
        
        return analytics

async def demonstrate_multi_agent_scenarios():
    """Demonstrate various multi-agent commerce scenarios"""
    
    print("\n" + "="*60)
    print("MULTI-AGENT COMMERCE SCENARIOS")
    print("="*60)
    
    orchestrator = CommerceOrchestrator()
    
    # Scenario 1: Cross-merchant product discovery
    print("\nScenario 1: Product Discovery Across Merchants")
    print("-" * 45)
    
    discovery_result = await orchestrator.discover_products("coffee")
    print(f"Found {discovery_result['products_found']} products matching 'coffee'")
    
    for product_id, product in discovery_result["products"].items():
        print(f"  {product['name']} - ${product['price']:.2f} at {product['merchant_name']}")
    
    # Scenario 2: Multi-merchant autonomous purchase
    print("\nScenario 2: Multi-Merchant Autonomous Purchase")
    print("-" * 42)
    
    shopping_list = [
        {"product_id": "prod_001", "quantity": 2},  # Apples from Fresh Foods
        {"product_id": "prod_006", "quantity": 1},  # Phone case from Tech Gadgets
        {"product_id": "prod_003", "quantity": 1}   # Coffee from Fresh Foods
    ]
    
    autonomous_result = await orchestrator.execute_multi_merchant_purchase(
        shopping_list, "autonomous"
    )
    
    print(f"Purchase status: {autonomous_result['status']}")
    print(f"Successful orders: {autonomous_result['successful_orders']}/{autonomous_result['total_merchants']}")
    print(f"Total amount: ${autonomous_result['total_amount']:.2f}")
    
    # Scenario 3: Human-present multi-merchant purchase
    print("\nScenario 3: Multi-Merchant Human-Present Purchase")
    print("-" * 45)
    
    shopping_list_2 = [
        {"product_id": "prod_002", "quantity": 1},  # Expensive headphones
        {"product_id": "prod_005", "quantity": 2}   # Bread
    ]
    
    human_present_result = await orchestrator.execute_multi_merchant_purchase(
        shopping_list_2, "human_present"
    )
    
    print(f"Purchase status: {human_present_result['status']}")
    print(f"Total amount: ${human_present_result['total_amount']:.2f}")
    
    # Analytics
    print("\nCommerce Analytics:")
    print("-" * 18)
    
    analytics = await orchestrator.get_commerce_analytics()
    print(f"Total merchants: {analytics['total_merchants']}")
    print(f"Total orders: {analytics['total_orders']}")
    print(f"Total revenue: ${analytics['total_revenue']:.2f}")
    
    for merchant_id, perf in analytics["merchant_performance"].items():
        print(f"  {perf['name']}: {perf['orders']} orders, ${perf['revenue']:.2f} revenue")

async def main():
    """Main demonstration of multi-agent commerce with A2A + AP2"""
    
    print("Multi-Agent Commerce with A2A + AP2 Integration")
    print("=" * 50)
    
    # Initialize orchestrator
    orchestrator = CommerceOrchestrator()
    
    # Basic product discovery
    print("\n1. Product Discovery...")
    discovery = await orchestrator.discover_products("organic")
    print(f"Found {discovery['products_found']} organic products")
    
    # Simple multi-merchant purchase
    print("\n2. Multi-Merchant Purchase...")
    
    simple_shopping_list = [
        {"product_id": "prod_001", "quantity": 1},  # Apples
        {"product_id": "prod_007", "quantity": 2}   # USB cables
    ]
    
    result = await orchestrator.execute_multi_merchant_purchase(
        simple_shopping_list, "autonomous"
    )
    
    print(f"Purchase completed: {result['status']}")
    
    # Demonstrate various scenarios
    await demonstrate_multi_agent_scenarios()
    
    print("\n" + "="*60)
    print("MULTI-AGENT COMMERCE DEMONSTRATION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
