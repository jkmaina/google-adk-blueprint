#!/usr/bin/env python3
"""
AP2 Credential Manager - Chapter 10
Manages creation and verification of verifiable credentials for AP2
"""

import json
import base64
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend

@dataclass
class IntentMandate:
    """Intent mandate verifiable credential"""
    user_id: str
    spending_limit: float
    valid_until: str
    authorized_merchants: list
    categories: list
    constraints: dict
    signature: str
    public_key: str
    created_at: str
    mandate_id: str

@dataclass
class CartMandate:
    """Cart mandate verifiable credential"""
    cart_id: str
    user_id: str
    items: list
    total_amount: float
    currency: str
    merchant_id: str
    user_signature: str
    agent_signature: str
    public_key: str
    timestamp: str

@dataclass
class PaymentMandate:
    """Payment mandate for payment networks"""
    transaction_id: str
    amount: float
    currency: str
    merchant_id: str
    transaction_type: str  # "human_present" or "autonomous"
    risk_indicators: dict
    mandate_reference: str
    signature: str
    timestamp: str

class CredentialManager:
    """Manages creation and verification of AP2 verifiable credentials"""
    
    def __init__(self, private_key_path: Optional[str] = None):
        if private_key_path:
            self.private_key = self._load_private_key(private_key_path)
        else:
            self.private_key = self._generate_key_pair()
        
        self.public_key = self.private_key.public_key()
    
    def create_intent_mandate(self, user_id: str, constraints: Dict[str, Any]) -> IntentMandate:
        """Create a cryptographically signed intent mandate"""
        
        mandate_id = self._generate_mandate_id("intent", user_id)
        
        mandate_data = {
            "user_id": user_id,
            "spending_limit": constraints.get("spending_limit", 1000.0),
            "valid_until": constraints.get("valid_until", 
                (datetime.utcnow() + timedelta(days=30)).isoformat()),
            "authorized_merchants": constraints.get("merchants", []),
            "categories": constraints.get("categories", []),
            "constraints": {
                "max_transaction_amount": constraints.get("max_transaction_amount", 500.0),
                "daily_limit": constraints.get("daily_limit", 1000.0),
                "require_confirmation_above": constraints.get("require_confirmation_above", 100.0)
            },
            "created_at": datetime.utcnow().isoformat(),
            "mandate_id": mandate_id
        }
        
        # Create cryptographic signature
        signature = self._sign_data(mandate_data)
        public_key_pem = self._serialize_public_key()
        
        return IntentMandate(
            **mandate_data,
            signature=signature,
            public_key=public_key_pem
        )
    
    def create_cart_mandate(self, cart_data: Dict[str, Any], user_signature: str) -> CartMandate:
        """Create a signed cart mandate for human-present transactions"""
        
        mandate_data = {
            "cart_id": cart_data["id"],
            "user_id": cart_data["user_id"],
            "items": cart_data["items"],
            "total_amount": cart_data["total"],
            "currency": cart_data.get("currency", "USD"),
            "merchant_id": cart_data["merchant_id"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Create agent signature
        agent_signature = self._sign_data(mandate_data)
        public_key_pem = self._serialize_public_key()
        
        return CartMandate(
            **mandate_data,
            user_signature=user_signature,
            agent_signature=agent_signature,
            public_key=public_key_pem
        )
    
    def create_payment_mandate(self, transaction_data: Dict[str, Any], 
                             mandate_type: str) -> PaymentMandate:
        """Create payment mandate for payment network"""
        
        transaction_id = self._generate_transaction_id()
        
        # Determine risk indicators based on transaction type
        risk_indicators = self._calculate_risk_indicators(transaction_data, mandate_type)
        
        mandate_data = {
            "transaction_id": transaction_id,
            "amount": transaction_data["amount"],
            "currency": transaction_data.get("currency", "USD"),
            "merchant_id": transaction_data["merchant_id"],
            "transaction_type": mandate_type,
            "risk_indicators": risk_indicators,
            "mandate_reference": transaction_data.get("mandate_reference", ""),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        signature = self._sign_data(mandate_data)
        
        return PaymentMandate(
            **mandate_data,
            signature=signature
        )
    
    def verify_intent_mandate(self, mandate: IntentMandate) -> Dict[str, Any]:
        """Verify intent mandate signature and validity"""
        
        # Extract data for verification
        mandate_dict = asdict(mandate)
        signature = mandate_dict.pop("signature")
        public_key_pem = mandate_dict.pop("public_key")
        
        # Verify signature
        signature_valid = self._verify_signature(mandate_dict, signature, public_key_pem)
        
        # Check expiration
        valid_until = datetime.fromisoformat(mandate.valid_until)
        is_expired = datetime.utcnow() > valid_until
        
        # Check spending limit
        spending_limit_valid = mandate.spending_limit > 0
        
        return {
            "valid": signature_valid and not is_expired and spending_limit_valid,
            "signature_valid": signature_valid,
            "expired": is_expired,
            "spending_limit_valid": spending_limit_valid,
            "expires_at": mandate.valid_until,
            "remaining_limit": mandate.spending_limit
        }
    
    def verify_cart_mandate(self, mandate: CartMandate) -> Dict[str, Any]:
        """Verify cart mandate signatures and data integrity"""
        
        # Extract data for verification
        mandate_dict = asdict(mandate)
        agent_signature = mandate_dict.pop("agent_signature")
        user_signature = mandate_dict.pop("user_signature")
        public_key_pem = mandate_dict.pop("public_key")
        
        # Verify agent signature
        agent_signature_valid = self._verify_signature(mandate_dict, agent_signature, public_key_pem)
        
        # Verify user signature (simplified - in real implementation would use user's public key)
        user_signature_valid = len(user_signature) > 0  # Simplified check
        
        # Verify data integrity
        total_calculated = sum(item.get("subtotal", 0) for item in mandate.items)
        amount_matches = abs(total_calculated - mandate.total_amount) < 0.01
        
        return {
            "valid": agent_signature_valid and user_signature_valid and amount_matches,
            "agent_signature_valid": agent_signature_valid,
            "user_signature_valid": user_signature_valid,
            "amount_matches": amount_matches,
            "calculated_total": total_calculated,
            "declared_total": mandate.total_amount
        }
    
    def update_intent_mandate_usage(self, mandate: IntentMandate, 
                                  amount_spent: float) -> IntentMandate:
        """Update intent mandate after a purchase"""
        
        # Create updated mandate with reduced spending limit
        updated_data = asdict(mandate)
        updated_data["spending_limit"] -= amount_spent
        updated_data.pop("signature")  # Remove old signature
        updated_data.pop("public_key")
        
        # Re-sign the updated mandate
        new_signature = self._sign_data(updated_data)
        public_key_pem = self._serialize_public_key()
        
        return IntentMandate(
            **updated_data,
            signature=new_signature,
            public_key=public_key_pem
        )
    
    def create_credential_proof(self, credential: Any, challenge: str) -> Dict[str, Any]:
        """Create zero-knowledge proof for credential (simplified)"""
        
        # In a real implementation, this would create a proper ZK proof
        credential_hash = self._hash_credential(credential)
        
        proof_data = {
            "credential_hash": credential_hash,
            "challenge": challenge,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        proof_signature = self._sign_data(proof_data)
        
        return {
            "proof": proof_data,
            "signature": proof_signature,
            "public_key": self._serialize_public_key()
        }
    
    def _generate_key_pair(self):
        """Generate RSA key pair for signing"""
        return rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
    
    def _load_private_key(self, key_path: str):
        """Load private key from file"""
        with open(key_path, 'rb') as key_file:
            return serialization.load_pem_private_key(
                key_file.read(),
                password=None,
                backend=default_backend()
            )
    
    def _serialize_public_key(self) -> str:
        """Serialize public key to PEM format"""
        pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return pem.decode('utf-8')
    
    def _sign_data(self, data: Dict[str, Any]) -> str:
        """Create cryptographic signature for data"""
        # Serialize data consistently
        data_bytes = json.dumps(data, sort_keys=True).encode('utf-8')
        
        # Create signature
        signature = self.private_key.sign(
            data_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return base64.b64encode(signature).decode('utf-8')
    
    def _verify_signature(self, data: Dict[str, Any], signature: str, 
                         public_key_pem: str) -> bool:
        """Verify cryptographic signature"""
        try:
            # Load public key
            public_key = serialization.load_pem_public_key(
                public_key_pem.encode(),
                backend=default_backend()
            )
            
            # Decode signature
            signature_bytes = base64.b64decode(signature)
            
            # Serialize data consistently
            data_bytes = json.dumps(data, sort_keys=True).encode('utf-8')
            
            # Verify signature
            public_key.verify(
                signature_bytes,
                data_bytes,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
            
        except Exception as e:
            print(f"Signature verification failed: {e}")
            return False
    
    def _generate_mandate_id(self, mandate_type: str, user_id: str) -> str:
        """Generate unique mandate ID"""
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        return f"{mandate_type}_{user_id}_{timestamp}"
    
    def _generate_transaction_id(self) -> str:
        """Generate unique transaction ID"""
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')
        return f"txn_{timestamp}"
    
    def _hash_credential(self, credential: Any) -> str:
        """Create hash of credential for integrity checking"""
        credential_str = json.dumps(asdict(credential), sort_keys=True)
        return hashlib.sha256(credential_str.encode()).hexdigest()
    
    def _calculate_risk_indicators(self, transaction_data: Dict[str, Any], 
                                 mandate_type: str) -> Dict[str, Any]:
        """Calculate risk indicators for payment network"""
        
        risk_indicators = {
            "agent_initiated": True,
            "transaction_type": mandate_type,
            "amount_category": self._categorize_amount(transaction_data["amount"]),
            "merchant_known": transaction_data.get("merchant_verified", False),
            "user_present": mandate_type == "human_present"
        }
        
        # Calculate risk score (simplified)
        risk_score = 0.1  # Base risk for agent transactions
        
        if mandate_type == "autonomous":
            risk_score += 0.2
        
        if transaction_data["amount"] > 1000:
            risk_score += 0.3
        
        risk_indicators["risk_score"] = min(risk_score, 1.0)
        
        return risk_indicators
    
    def _categorize_amount(self, amount: float) -> str:
        """Categorize transaction amount for risk assessment"""
        if amount < 10:
            return "micro"
        elif amount < 100:
            return "small"
        elif amount < 1000:
            return "medium"
        else:
            return "large"

async def main():
    """Demonstrate credential manager capabilities"""
    print("AP2 Credential Manager Demo")
    print("=" * 35)
    
    # Initialize credential manager
    credential_manager = CredentialManager()
    
    print("\n1. Creating Intent Mandate...")
    
    # Create intent mandate
    intent_mandate = credential_manager.create_intent_mandate(
        user_id="user123",
        constraints={
            "spending_limit": 500.0,
            "merchants": ["merchant_456", "merchant_789"],
            "categories": ["groceries", "electronics"],
            "max_transaction_amount": 200.0,
            "daily_limit": 300.0
        }
    )
    
    print(f"Intent Mandate ID: {intent_mandate.mandate_id}")
    print(f"Spending Limit: ${intent_mandate.spending_limit}")
    
    print("\n2. Verifying Intent Mandate...")
    
    # Verify intent mandate
    verification_result = credential_manager.verify_intent_mandate(intent_mandate)
    print(f"Verification Result: {verification_result}")
    
    print("\n3. Creating Cart Mandate...")
    
    # Create cart mandate
    cart_data = {
        "id": "cart_123",
        "user_id": "user123",
        "items": [
            {"product_id": "prod_001", "name": "Apples", "price": 4.99, "quantity": 2, "subtotal": 9.98},
            {"product_id": "prod_003", "name": "Coffee", "price": 12.99, "quantity": 1, "subtotal": 12.99}
        ],
        "total": 22.97,
        "merchant_id": "merchant_456"
    }
    
    cart_mandate = credential_manager.create_cart_mandate(
        cart_data=cart_data,
        user_signature="user_signature_abc123"
    )
    
    print(f"Cart Mandate ID: {cart_mandate.cart_id}")
    print(f"Total Amount: ${cart_mandate.total_amount}")
    
    print("\n4. Verifying Cart Mandate...")
    
    # Verify cart mandate
    cart_verification = credential_manager.verify_cart_mandate(cart_mandate)
    print(f"Cart Verification: {cart_verification}")
    
    print("\n5. Creating Payment Mandate...")
    
    # Create payment mandate
    payment_mandate = credential_manager.create_payment_mandate(
        transaction_data={
            "amount": 22.97,
            "merchant_id": "merchant_456",
            "mandate_reference": intent_mandate.mandate_id
        },
        mandate_type="autonomous"
    )
    
    print(f"Payment Mandate Transaction ID: {payment_mandate.transaction_id}")
    print(f"Risk Score: {payment_mandate.risk_indicators['risk_score']}")
    
    print("\n6. Updating Intent Mandate Usage...")
    
    # Update intent mandate after purchase
    updated_mandate = credential_manager.update_intent_mandate_usage(
        intent_mandate, 22.97
    )
    
    print(f"Original Spending Limit: ${intent_mandate.spending_limit}")
    print(f"Updated Spending Limit: ${updated_mandate.spending_limit}")
    
    print("\n7. Creating Credential Proof...")
    
    # Create credential proof
    proof = credential_manager.create_credential_proof(
        intent_mandate, 
        challenge="prove_spending_authority"
    )
    
    print(f"Credential Proof Created: {proof['proof']['credential_hash'][:16]}...")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
