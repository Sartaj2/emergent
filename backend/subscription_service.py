from datetime import datetime, timezone, timedelta
from typing import Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

class SubscriptionService:
    # Pricing in INR
    PRICING = {
        "monthly": {"amount": 49, "duration_days": 30},
        "yearly": {"amount": 299, "duration_days": 365}
    }
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def get_subscription(self, user_id: str) -> Optional[Dict]:
        """Get user's subscription status"""
        subscription = await self.db.subscriptions.find_one(
            {"user_id": user_id},
            {"_id": 0}
        )
        return subscription
    
    async def is_premium(self, user_id: str) -> bool:
        """Check if user has active premium subscription"""
        subscription = await self.get_subscription(user_id)
        if not subscription:
            return False
        
        if not subscription.get("is_premium"):
            return False
        
        # Check if subscription is still valid
        if subscription.get("subscription_end"):
            end_date = datetime.fromisoformat(subscription["subscription_end"])
            if end_date.tzinfo is None:
                end_date = end_date.replace(tzinfo=timezone.utc)
            
            if end_date < datetime.now(timezone.utc):
                # Expired - update status
                await self.db.subscriptions.update_one(
                    {"user_id": user_id},
                    {"$set": {
                        "is_premium": False,
                        "payment_status": "expired"
                    }}
                )
                return False
        
        return True
    
    async def activate_subscription(self, user_id: str, plan_type: str, payment_token: str = "MOCK_TOKEN") -> Dict:
        """Activate premium subscription (mock payment for now)"""
        if plan_type not in self.PRICING:
            raise ValueError("Invalid plan type")
        
        # Mock payment verification
        if not self._verify_mock_payment(payment_token, plan_type):
            raise ValueError("Payment verification failed")
        
        # Calculate subscription period
        pricing = self.PRICING[plan_type]
        start_date = datetime.now(timezone.utc)
        end_date = start_date + timedelta(days=pricing["duration_days"])
        
        # Update subscription
        await self.db.subscriptions.update_one(
            {"user_id": user_id},
            {"$set": {
                "is_premium": True,
                "plan_type": plan_type,
                "subscription_start": start_date.isoformat(),
                "subscription_end": end_date.isoformat(),
                "payment_status": "active"
            }}
        )
        
        return {
            "status": "success",
            "plan_type": plan_type,
            "amount": pricing["amount"],
            "subscription_end": end_date.isoformat()
        }
    
    def _verify_mock_payment(self, payment_token: str, plan_type: str) -> bool:
        """Mock payment verification - always returns True for testing"""
        # In production, this would verify with Google Play / Apple IAP
        return payment_token.startswith("MOCK_TOKEN") or payment_token.startswith("test_")
    
    async def cancel_subscription(self, user_id: str) -> Dict:
        """Cancel premium subscription"""
        await self.db.subscriptions.update_one(
            {"user_id": user_id},
            {"$set": {
                "is_premium": False,
                "payment_status": "cancelled"
            }}
        )
        
        return {"status": "success", "message": "Subscription cancelled"}
    
    async def get_subscription_status(self, user_id: str) -> Dict:
        """Get detailed subscription status"""
        subscription = await self.get_subscription(user_id)
        
        if not subscription or not subscription.get("is_premium"):
            return {
                "user_id": user_id,
                "is_premium": False,
                "plan_type": None,
                "days_remaining": None,
                "subscription_end": None
            }
        
        # Calculate days remaining
        end_date = datetime.fromisoformat(subscription["subscription_end"])
        if end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        
        days_remaining = (end_date - datetime.now(timezone.utc)).days
        
        return {
            "user_id": user_id,
            "is_premium": subscription["is_premium"],
            "plan_type": subscription["plan_type"],
            "days_remaining": max(0, days_remaining),
            "subscription_end": subscription["subscription_end"]
        }
