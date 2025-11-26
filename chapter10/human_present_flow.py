#!/usr/bin/env python3
"""
Human-Present Transaction Flow - Chapter 10
Demonstrates AP2 human-present transaction implementation
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from ap2_shopping_agent import AP2ShoppingAgent
from credential_manager import CredentialManager, CartMandate

class UserInterface:
    """Simulates user interface for human-present transactions"""
    
    def __init__(self):
        self.user_id = "user123"
        self.user_private_key = "user_private_key_simulation"
    
    async def display_cart_for_approval(self, cart_data: Dict[str, Any]) -> Dict[str, Any]:
        """Display cart to user and get approval"""
        print("\n" + "="*50)
        print("CART APPROVAL REQUEST")
        print("="*50)
        
        print(f"Cart ID: {cart_data['id']}")
        print(f"Items ({len(cart_data['items'])}):")
        
        for item in cart_data['items']:
            print(f"  - {item['name']} x{item['quantity']} @ ${item['price']:.2f} = ${item['subtotal']:.2f}")
        
        print(f"\nTotal: ${cart_data['total']:.2f}")
        print(f"Merchant: {cart_data.get('merchant_id', 'Unknown')}")
        
        # Simulate user decision
        print("\nDo you approve this purchase? (y/n)")
        
        # For demo, automatically approve reasonable amounts
        if cart_data['total'] < 100:
            approval = "y"
            print(f"Auto-approved (amount < $100): {approval}")
        else:
            approval = "n"
            print(f"Auto-rejected (amount >= $100): {approval}")
        
        if approval.lower() == 'y':
            # Generate user signature
            user_signature = self._generate_user_signature(cart_data)
            
            return {
                "approved": True,
                "user_signature": user_signature,
                "timestamp": datetime.utcnow().isoformat(),
                "approval_method": "digital_signature"
            }
        else:
            return {
                "approved": False,
                "reason": "User declined the purchase",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _generate_user_signature(self, cart_data: Dict[str, Any]) -> str:
        """Generate user's cryptographic signature for cart approval"""
        # In real implementation, this would use user's private key
        # For demo, we'll create a simulated signature
        
        import hashlib
        import json
        
        cart_string = json.dumps(cart_data, sort_keys=True)
        signature_data = f"{self.user_id}:{cart_string}:{self.user_private_key}"
        
        return hashlib.sha256(signature_data.encode()).hexdigest()

class HumanPresentPaymentProcessor:
    """Processes human-present AP2 transactions"""
    
    def __init__(self, merchant_id: str):
        self.merchant_id = merchant_id
        self.credential_manager = CredentialManager()
        self.transaction_log = []
    
    async def process_human_present_transaction(self, cart_data: Dict[str, Any], 
                                             user_approval: Dict[str, Any]) -> Dict[str, Any]:
        """Process complete human-present transaction"""
        
        if not user_approval["approved"]:
            return {
                "status": "declined",
                "reason": user_approval.get("reason", "User declined"),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        try:
            # 1. Create cart mandate with user signature
            cart_mandate = self.credential_manager.create_cart_mandate(
                cart_data=cart_data,
                user_signature=user_approval["user_signature"]
            )
            
            # 2. Verify cart mandate
            verification_result = self.credential_manager.verify_cart_mandate(cart_mandate)
            
            if not verification_result["valid"]:
                return {
                    "status": "error",
                    "reason": "Cart mandate verification failed",
                    "verification_details": verification_result,
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # 3. Create payment mandate for payment network
            payment_mandate = self.credential_manager.create_payment_mandate(
                transaction_data={
                    "amount": cart_data["total"],
                    "merchant_id": self.merchant_id,
                    "mandate_reference": cart_mandate.cart_id
                },
                mandate_type="human_present"
            )
            
            # 4. Submit to payment network
            payment_result = await self._submit_to_payment_network(payment_mandate, cart_mandate)
            
            # 5. Record transaction
            transaction_record = {
                "transaction_id": payment_mandate.transaction_id,
                "cart_mandate_id": cart_mandate.cart_id,
                "user_id": cart_data["user_id"],
                "amount": cart_data["total"],
                "status": payment_result["status"],
                "payment_method": "human_present_ap2",
                "timestamp": datetime.utcnow().isoformat(),
                "verification_result": verification_result,
                "payment_network_response": payment_result
            }
            
            self.transaction_log.append(transaction_record)
            
            return {
                "status": "success",
                "transaction_id": payment_mandate.transaction_id,
                "amount": cart_data["total"],
                "cart_mandate": cart_mandate,
                "payment_mandate": payment_mandate,
                "transaction_record": transaction_record
            }
            
        except Exception as e:
            error_record = {
                "status": "error",
                "reason": f"Transaction processing failed: {str(e)}",
                "cart_data": cart_data,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.transaction_log.append(error_record)
            return error_record
    
    async def _submit_to_payment_network(self, payment_mandate, cart_mandate) -> Dict[str, Any]:
        """Submit payment to payment network with AP2 context"""
        
        # Simulate payment network processing
        await asyncio.sleep(0.1)  # Simulate network delay
        
        # Payment networks can use AP2 context for better risk assessment
        risk_assessment = {
            "user_present": True,
            "explicit_authorization": True,
            "cryptographic_proof": True,
            "agent_mediated": True,
            "risk_score": 0.1  # Low risk due to explicit user authorization
        }
        
        # Simulate payment processing
        if payment_mandate.amount < 1000:  # Auto-approve smaller amounts
            return {
                "status": "approved",
                "authorization_code": f"AUTH_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "network_transaction_id": f"NET_{payment_mandate.transaction_id}",
                "risk_assessment": risk_assessment,
                "processing_time_ms": 150
            }
        else:
            return {
                "status": "declined",
                "decline_reason": "Amount exceeds auto-approval limit",
                "risk_assessment": risk_assessment,
                "processing_time_ms": 100
            }
    
    def get_transaction_history(self) -> Dict[str, Any]:
        """Get transaction history for this processor"""
        return {
            "merchant_id": self.merchant_id,
            "total_transactions": len(self.transaction_log),
            "successful_transactions": len([t for t in self.transaction_log if t.get("status") == "success"]),
            "transactions": self.transaction_log
        }

class HumanPresentOrchestrator:
    """Orchestrates complete human-present transaction flow"""
    
    def __init__(self):
        self.user_interface = UserInterface()
        self.shopping_agent = AP2ShoppingAgent("user123")
        self.payment_processor = HumanPresentPaymentProcessor("merchant_456")
    
    async def execute_shopping_flow(self) -> Dict[str, Any]:
        """Execute complete human-present shopping and payment flow"""
        
        print("Starting Human-Present AP2 Transaction Flow")
        print("=" * 45)
        
        try:
            # 1. User shops with agent assistance
            print("\n1. Shopping Phase...")
            
            # Search for products
            search_results = await self.shopping_agent.search_products("coffee")
            print(f"Found {search_results['count']} products")
            
            # Add items to cart
            await self.shopping_agent.add_to_cart("prod_001", 2)  # Apples
            await self.shopping_agent.add_to_cart("prod_003", 1)  # Coffee
            
            cart_summary = await self.shopping_agent.get_cart_summary()
            print(f"Cart total: ${cart_summary['total_amount']:.2f}")
            
            # 2. Prepare for checkout
            print("\n2. Checkout Preparation...")
            
            payment_prep = await self.shopping_agent.prepare_payment("human_present")
            
            if payment_prep["type"] != "human_present":
                return {
                    "status": "error",
                    "reason": "Expected human-present transaction type"
                }
            
            # 3. Get user approval
            print("\n3. User Approval Phase...")
            
            cart_data = payment_prep["cart_data"]
            cart_data["user_id"] = self.shopping_agent.user_id
            cart_data["merchant_id"] = "merchant_456"
            
            user_approval = await self.user_interface.display_cart_for_approval(cart_data)
            
            if not user_approval["approved"]:
                return {
                    "status": "cancelled",
                    "reason": "User declined the purchase",
                    "cart_data": cart_data
                }
            
            # 4. Process payment
            print("\n4. Payment Processing...")
            
            payment_result = await self.payment_processor.process_human_present_transaction(
                cart_data, user_approval
            )
            
            # 5. Complete transaction
            if payment_result["status"] == "success":
                print("\n5. Transaction Completion...")
                
                # Clear the cart
                self.shopping_agent.active_cart = {"items": [], "total": 0.0, "id": None}
                
                print(f"✅ Transaction completed successfully!")
                print(f"Transaction ID: {payment_result['transaction_id']}")
                print(f"Amount: ${payment_result['amount']:.2f}")
            
            return payment_result
            
        except Exception as e:
            return {
                "status": "error",
                "reason": f"Transaction flow failed: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }

async def demonstrate_human_present_variations():
    """Demonstrate different human-present transaction scenarios"""
    
    print("\n" + "="*60)
    print("HUMAN-PRESENT TRANSACTION VARIATIONS")
    print("="*60)
    
    # Scenario 1: Small purchase (auto-approved)
    print("\nScenario 1: Small Purchase (Auto-Approved)")
    print("-" * 40)
    
    orchestrator1 = HumanPresentOrchestrator()
    
    # Add small items
    await orchestrator1.shopping_agent.add_to_cart("prod_001", 1)  # $4.99
    
    result1 = await orchestrator1.execute_shopping_flow()
    print(f"Result: {result1['status']}")
    
    # Scenario 2: Large purchase (requires explicit approval)
    print("\nScenario 2: Large Purchase")
    print("-" * 25)
    
    orchestrator2 = HumanPresentOrchestrator()
    
    # Add expensive items
    await orchestrator2.shopping_agent.add_to_cart("prod_002", 2)  # $179.98
    
    result2 = await orchestrator2.execute_shopping_flow()
    print(f"Result: {result2['status']}")
    
    # Scenario 3: Mixed cart with multiple merchants (would require separate processing)
    print("\nScenario 3: Multi-Merchant Cart")
    print("-" * 30)
    
    orchestrator3 = HumanPresentOrchestrator()
    
    await orchestrator3.shopping_agent.add_to_cart("prod_001", 1)  # merchant_456
    await orchestrator3.shopping_agent.add_to_cart("prod_002", 1)  # merchant_789
    
    cart_summary = await orchestrator3.shopping_agent.get_cart_summary()
    print(f"Multi-merchant cart total: ${cart_summary['total_amount']:.2f}")
    print("Note: Real implementation would split cart by merchant")

async def main():
    """Main demonstration of human-present AP2 transactions"""
    
    print("AP2 Human-Present Transaction Flow Demo")
    print("=" * 42)
    
    # Execute main shopping flow
    orchestrator = HumanPresentOrchestrator()
    result = await orchestrator.execute_shopping_flow()
    
    print(f"\nFinal Result: {result}")
    
    # Show transaction history
    if result.get("status") == "success":
        history = orchestrator.payment_processor.get_transaction_history()
        print(f"\nTransaction History: {history}")
    
    # Demonstrate variations
    await demonstrate_human_present_variations()
    
    print("\n" + "="*60)
    print("HUMAN-PRESENT FLOW COMPLETE")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
