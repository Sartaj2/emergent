from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class User(BaseModel):
    user_id: str
    email: EmailStr
    name: str
    picture: Optional[str] = None
    password_hash: Optional[str] = None
    created_at: str
    
class UserSession(BaseModel):
    user_id: str
    session_token: str
    expires_at: str
    created_at: str

class Subscription(BaseModel):
    user_id: str
    is_premium: bool = False
    plan_type: Optional[str] = None  # 'monthly' or 'yearly'
    subscription_start: Optional[str] = None
    subscription_end: Optional[str] = None
    platform: str = 'web'  # 'web', 'android', 'ios'
    payment_status: str = 'none'  # 'none', 'pending', 'active', 'expired', 'cancelled'
    
class Bookmark(BaseModel):
    user_id: str
    affair_id: str
    created_at: str

# Request/Response models
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SubscriptionStatusResponse(BaseModel):
    user_id: str
    is_premium: bool
    plan_type: Optional[str]
    days_remaining: Optional[int]
    subscription_end: Optional[str]

class ActivateSubscriptionRequest(BaseModel):
    plan_type: str  # 'monthly' or 'yearly'
    payment_token: Optional[str] = 'MOCK_TOKEN'  # Mock for now
