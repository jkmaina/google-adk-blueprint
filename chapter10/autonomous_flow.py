#!/usr/bin/env python3
"""
Autonomous Transaction Flow - Chapter 10
Demonstrates AP2 autonomous (human-not-present) transaction implementation
"""

import asyncio
from typing import Dict, Any, List
from datetime import datetime, timedelta
from ap2_shopping_agent import AP2ShoppingAgent
from credential_manager import CredentialManager, IntentMandate

class AutonomousPaymentProcessor:
    """Processes autonomous AP2 transactions"""
    
    def __init__(self, merchant_id: str):
        self.merchant_id = merchant_id
        self.credential_manager = CredentialManager()
        self.transaction_log = []
        self.daily_spending_tracker = {}
    
    async def process_autonomous_transaction(self, intent_mandate: IntentMandate, 
                                          cart_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process autonomous transaction using intent mandate"""
        
        try:
            # 1. Verify intent mandate is valid
            verification_result = self.credential_manager.verify_intent_mandate(intent_mandate)
            
            if not verification_result["valid"]:
                return {
                    "status": "declined",
                    "reason": "Intent mandate verification failed",
                    "verification_details": verification_result,
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # 2. Check transaction constraints
            constraint_check = self._check_transaction_constraints(intent_mandate, cart_data)
            
            if not constraint_check["allowed"]:
                return {
                    "status": "declined",
                    "reason": constraint_check["reason"],
                    "constraint_details": constraint_check,
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # 3. Create payment mandate
            payment_mandate = self.credential_manager.create_payment_mandate(
                transaction_data={
                    "amount": cart_data["total"],
                    "merchant_id": self.merchant_id,
                    "mandate_reference": intent_mandate.mandate_id
                },
                mandate_type="autonomous"
            )
            
            # 4. Submit to payment network
            payment_result = await self._submit_autonomous_payment(payment_mandate, intent_mandate)
            
            # 5. Update spending tracking
            if payment_result["status"] == "approved":
                self._update_spending_tracking(intent_mandate.user_id, cart_data["total"])
            
            # 6. Record transaction
            transaction_record = {
                "transaction_id": payment_mandate.transaction_id,
                "intent_mandate_id": intent_mandate.mandate_id,
                "user_id": intent_mandate.user_id,
                "amount": cart_data["total"],
                "status": payment_result["status"],
                "payment_method": "autonomous_ap2",
                "timestamp": datetime.utcnow().isoformat(),
                "constraint_check": constraint_check,
                "payment_network_response": payment_result
            }
            
            self.transaction_log.append(transaction_record)
            
            return {
                "status": payment_result["status"],
                "transaction_id": payment_mandate.transaction_id,
                "amount": cart_data["total"],
                "intent_mandate_id": intent_mandate.mandate_id,
                "payment_mandate": payment_mandate,
                "transaction_record": transaction_record,
                "remaining_limit": verification_result["remaining_limit"] - cart_data["total"]
            }
            
        except Exception as e:
            error_record = {
                "status": "error",
                "reason": f"Autonomous transaction processing failed: {str(e)}",
                "intent_mandate_id": intent_mandate.mandate_id,
                "cart_data": cart_data,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.transaction_log.append(error_record)
            return error_record
    
    def _check_transaction_constraints(self, intent_mandate: IntentMandate, 
                                     cart_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check if transaction meets all intent mandate constraints"""
        
        constraints = intent_mandate.constraints
        
        # Check single transaction limit
        max_transaction = constraints.get("max_transaction_amount", float('inf'))
        if cart_data["total"] > max_transaction:
            return {
                "allowed": False,
                "reason": f"Transaction amount ${cart_data['total']:.2f} exceeds limit ${max_transaction:.2f}",
                "constraint_type": "max_transaction_amount"
            }
        
        # Check daily spending limit
        daily_limit = constraints.get("daily_limit", float('inf'))
        today = datetime.utcnow().date().isoformat()
        daily_spent = self.daily_spending_tracker.get(f"{intent_mandate.user_id}_{today}", 0)
        
        if daily_spent + cart_data["total"] > daily_limit:
            return {
                "allowed": False,
                "reason": f"Daily limit exceeded: ${daily_spent + cart_data['total']:.2f} > ${daily_limit:.2f}",
                "constraint_type": "daily_limit",
                "daily_spent": daily_spent
            }
        
        # Check merchant authorization
        if (intent_mandate.authorized_merchants and 
            self.merchant_id not in intent_mandate.authorized_merchants):
            return {
                "allowed": False,
                "reason": f"Merchant {self.merchant_id} not authorized",
                "constraint_type": "merchant_authorization",
                "authorized_merchants": intent_mandate.authorized_merchants
            }
        
        # Check category authorization (simplified - assumes all items same category)
        if cart_data.get("category") and intent_mandate.categories:
            if cart_data["category"] not in intent_mandate.categories:
                return {
                    "allowed": False,
                    "reason": f"Category {cart_data['category']} not authorized",
                    "constraint_type": "category_authorization",
                    "authorized_categories": intent_mandate.categories
                }
        
        # Check confirmation requirement
        confirmation_threshold = constraints.get("require_confirmation_above", float('inf'))
        if cart_data["total"] > confirmation_threshold:
            return {
                "allowed": False,
                "reason": f"Amount ${cart_data['total']:.2f} requires user confirmation",
                "constraint_type": "confirmation_required",
                "threshold": confirmation_threshold
            }
        
        return {
            "allowed": True,
            "reason": "All constraints satisfied",
            "checks_passed": [
                "max_transaction_amount",
                "daily_limit", 
                "merchant_authorization",
                "category_authorization",
                "confirmation_threshold"
            ]
        }
    
    async def _submit_autonomous_payment(self, payment_mandate, intent_mandate) -> Dict[str, Any]:
        """Submit autonomous payment to payment network"""
        
        # Simulate payment network processing
        await asyncio.sleep(0.15)  # Simulate network delay
        
        # Enhanced risk assessment for autonomous transactions
        risk_assessment = {
            "user_present": False,
            "agent_initiated": True,
            "pre_authorized": True,
            "mandate_verified": True,
            "spending_pattern_normal": self._analyze_spending_pattern(intent_mandate.user_id),
            "risk_score": 0.3  # Higher base risk for autonomous transactions
        }
        
        # Adjust risk score based on amount and patterns
        if payment_mandate.amount > 100:
            risk_assessment["risk_score"] += 0.2
        
        if not risk_assessment["spending_pattern_normal"]:
            risk_assessment["risk_score"] += 0.3
        
        # Payment network decision
        if risk_assessment["risk_score"] < 0.7:
            return {
                "status": "approved",
                "authorization_code": f"AUTO_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "network_transaction_id": f"NET_{payment_mandate.transaction_id}",
                "risk_assessment": risk_assessment,
                "processing_time_ms": 200
            }
        else:
            return {
                "status": "declined",
                "decline_reason": "Risk score too high for autonomous transaction",
                "risk_assessment": risk_assessment,
                "processing_time_ms": 150,
                "suggested_action": "require_user_confirmation"
            }
    
    def _update_spending_tracking(self, user_id: str, amount: float):
        """Update daily spending tracking"""
        today = datetime.utcnow().date().isoformat()
        key = f"{user_id}_{today}"
        
        self.daily_spending_tracker[key] = self.daily_spending_tracker.get(key, 0) + amount
    
    def _analyze_spending_pattern(self, user_id: str) -> bool:
        """Analyze if spending pattern is normal (simplified)"""
        # In real implementation, this would analyze historical patterns
        # For demo, we'll consider it normal if daily spending is reasonable
        
        today = datetime.utcnow().date().isoformat()
        daily_spent = self.daily_spending_tracker.get(f"{user_id}_{today}", 0)
        
        return daily_spent < 500  # Simplified normal spending threshold

class AutonomousShoppingOrchestrator:
    """Orchestrates autonomous shopping scenarios"""
    
    def __init__(self):
        self.credential_manager = CredentialManager()
        self.shopping_agent = AP2ShoppingAgent("user123")
        self.payment_processor = AutonomousPaymentProcessor("merchant_456")
    
    async def setup_user_preferences(self) -> IntentMandate:
        """Set up user's autonomous shopping preferences"""
        
        print("Setting up autonomous shopping preferences...")
        
        # Create intent mandate with user's preferences
        intent_mandate = self.credential_manager.create_intent_mandate(
            user_id="user123",
            constraints={
                "spending_limit": 300.0,
                "merchants": ["merchant_456", "merchant_789"],
                "categories": ["groceries", "household"],
                "max_transaction_amount": 50.0,
                "daily_limit": 100.0,
                "require_confirmation_above": 75.0
            }
        )
        
        # Set mandate in shopping agent
        await self.shopping_agent.set_intent_mandate(intent_mandate.__dict__)
        
        print(f"✅ Intent mandate created: {intent_mandate.mandate_id}")
        print(f"   Spending limit: ${intent_mandate.spending_limit}")
        print(f"   Daily limit: ${intent_mandate.constraints['daily_limit']}")
        
        return intent_mandate
    
    async def execute_autonomous_shopping(self, shopping_scenario: str) -> Dict[str, Any]:
        """Execute autonomous shopping based on scenario"""
        
        print(f"\nExecuting autonomous shopping scenario: {shopping_scenario}")
        print("-" * 50)
        
        # Different shopping scenarios
        if shopping_scenario == "weekly_groceries":
            await self.shopping_agent.add_to_cart("prod_001", 3)  # Apples
            await self.shopping_agent.add_to_cart("prod_003", 2)  # Coffee
            
        elif shopping_scenario == "emergency_purchase":
            await self.shopping_agent.add_to_cart("prod_001", 1)  # Quick grocery item
            
        elif shopping_scenario == "bulk_purchase":
            await self.shopping_agent.add_to_cart("prod_003", 5)  # Bulk coffee
            
        elif shopping_scenario == "expensive_item":
            await self.shopping_agent.add_to_cart("prod_002", 1)  # Expensive headphones
        
        # Get cart summary
        cart_summary = await self.shopping_agent.get_cart_summary()
        print(f"Cart total: ${cart_summary['total_amount']:.2f}")
        print(f"Can auto-purchase: {cart_summary['can_auto_purchase']}")
        
        # Attempt autonomous purchase
        if cart_summary['can_auto_purchase']:
            result = await self.shopping_agent.process_autonomous_purchase()
            print(f"✅ Autonomous purchase completed: {result['transaction_id']}")
            return result
        else:
            print("❌ Autonomous purchase not allowed - requires user approval")
            return {
                "status": "requires_approval",
                "reason": "Cart exceeds autonomous purchase constraints",
                "cart": cart_summary
            }

async def demonstrate_constraint_scenarios():
    """Demonstrate different constraint scenarios"""
    
    print("\n" + "="*60)
    print("AUTONOMOUS TRANSACTION CONSTRAINT SCENARIOS")
    print("="*60)
    
    orchestrator = AutonomousShoppingOrchestrator()
    intent_mandate = await orchestrator.setup_user_preferences()
    
    scenarios = [
        ("weekly_groceries", "Normal weekly grocery shopping"),
        ("emergency_purchase", "Quick emergency purchase"),
        ("bulk_purchase", "Bulk purchase testing daily limits"),
        ("expensive_item", "Expensive item exceeding constraints")
    ]
    
    results = []
    
    for scenario_name, description in scenarios:
        print(f"\n{description}")
        print("=" * len(description))
        
        # Reset cart for each scenario
        orchestrator.shopping_agent.active_cart = {"items": [], "total": 0.0, "id": None}
        
        result = await orchestrator.execute_autonomous_shopping(scenario_name)
        results.append({
            "scenario": scenario_name,
            "description": description,
            "result": result
        })
    
    # Summary
    print(f"\n{'='*60}")
    print("SCENARIO RESULTS SUMMARY")
    print("="*60)
    
    for result in results:
        status = result["result"]["status"]
        print(f"{result['scenario']:20} | {status:15} | {result['description']}")
    
    return results

async def demonstrate_spending_tracking():
    """Demonstrate daily spending tracking and limits"""
    
    print("\n" + "="*60)
    print("DAILY SPENDING TRACKING DEMONSTRATION")
    print("="*60)
    
    orchestrator = AutonomousShoppingOrchestrator()
    intent_mandate = await orchestrator.setup_user_preferences()
    
    # Simulate multiple purchases throughout the day
    daily_purchases = [
        ("Morning coffee run", "prod_003", 1),
        ("Lunch groceries", "prod_001", 2),
        ("Afternoon snack", "prod_001", 1),
        ("Evening groceries", "prod_003", 1)
    ]
    
    total_daily_spent = 0
    
    for purchase_name, product_id, quantity in daily_purchases:
        print(f"\n{purchase_name}:")
        
        # Reset cart
        orchestrator.shopping_agent.active_cart = {"items": [], "total": 0.0, "id": None}
        
        # Add item
        await orchestrator.shopping_agent.add_to_cart(product_id, quantity)
        
        # Check if can purchase
        cart_summary = await orchestrator.shopping_agent.get_cart_summary()
        
        if cart_summary['can_auto_purchase']:
            result = await orchestrator.shopping_agent.process_autonomous_purchase()
            total_daily_spent += cart_summary['total_amount']
            print(f"  ✅ Purchase: ${cart_summary['total_amount']:.2f} (Daily total: ${total_daily_spent:.2f})")
        else:
            print(f"  ❌ Blocked: ${cart_summary['total_amount']:.2f} (Would exceed daily limit)")
    
    print(f"\nDaily spending summary: ${total_daily_spent:.2f} / ${intent_mandate.constraints['daily_limit']:.2f}")

async def main():
    """Main demonstration of autonomous AP2 transactions"""
    
    print("AP2 Autonomous Transaction Flow Demo")
    print("=" * 40)
    
    # Basic autonomous flow
    orchestrator = AutonomousShoppingOrchestrator()
    intent_mandate = await orchestrator.setup_user_preferences()
    
    # Execute a simple autonomous purchase
    result = await orchestrator.execute_autonomous_shopping("weekly_groceries")
    print(f"\nBasic autonomous purchase result: {result['status']}")
    
    # Demonstrate constraint scenarios
    await demonstrate_constraint_scenarios()
    
    # Demonstrate spending tracking
    await demonstrate_spending_tracking()
    
    # Show transaction history
    history = orchestrator.payment_processor.transaction_log
    print(f"\nTotal autonomous transactions processed: {len(history)}")
    
    successful = len([t for t in history if t.get("status") == "approved"])
    print(f"Successful transactions: {successful}")
    
    print("\n" + "="*60)
    print("AUTONOMOUS FLOW DEMONSTRATION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
