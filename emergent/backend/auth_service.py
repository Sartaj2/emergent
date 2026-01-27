import uuid
import hashlib
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict
from motor.motor_asyncio import AsyncIOMotorDatabase
from passlib.context import CryptContext
import requests

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        
    def hash_password(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def generate_session_token(self) -> str:
        """Generate a secure session token"""
        return f"session_{secrets.token_urlsafe(32)}"
    
    async def create_user(self, email: str, password: str, name: str) -> Dict:
        """Create a new user with email/password"""
        # Check if user exists
        existing = await self.db.users.find_one({"email": email}, {"_id": 0})
        if existing:
            raise ValueError("User already exists")
        
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        user_doc = {
            "user_id": user_id,
            "email": email,
            "name": name,
            "password_hash": self.hash_password(password),
            "picture": None,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await self.db.users.insert_one(user_doc)
        
        # Create default subscription (free)
        await self.create_default_subscription(user_id)
        
        return {"user_id": user_id, "email": email, "name": name}
    
    async def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        """Authenticate user with email/password"""
        user = await self.db.users.find_one({"email": email}, {"_id": 0})
        if not user:
            return None
        
        if not user.get("password_hash"):
            return None  # OAuth user
        
        if not self.verify_password(password, user["password_hash"]):
            return None
        
        return {
            "user_id": user["user_id"],
            "email": user["email"],
            "name": user["name"],
            "picture": user.get("picture")
        }
    
    async def create_session(self, user_id: str) -> str:
        """Create a new session for user"""
        session_token = self.generate_session_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        
        session_doc = {
            "user_id": user_id,
            "session_token": session_token,
            "expires_at": expires_at.isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        await self.db.user_sessions.insert_one(session_doc)
        return session_token
    
    async def validate_session(self, session_token: str) -> Optional[Dict]:
        """Validate session token and return user"""
        session = await self.db.user_sessions.find_one(
            {"session_token": session_token},
            {"_id": 0}
        )
        
        if not session:
            return None
        
        # Check expiry
        expires_at = datetime.fromisoformat(session["expires_at"])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        
        if expires_at < datetime.now(timezone.utc):
            await self.db.user_sessions.delete_one({"session_token": session_token})
            return None
        
        # Get user
        user = await self.db.users.find_one(
            {"user_id": session["user_id"]},
            {"_id": 0}
        )
        
        if not user:
            return None
        
        return {
            "user_id": user["user_id"],
            "email": user["email"],
            "name": user["name"],
            "picture": user.get("picture")
        }
    
    async def delete_session(self, session_token: str):
        """Delete a session (logout)"""
        await self.db.user_sessions.delete_one({"session_token": session_token})
    
    async def process_google_session(self, session_id: str) -> Dict:
        """Process Google OAuth session_id from Emergent Auth"""
        # Call Emergent Auth API
        response = requests.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code != 200:
            raise ValueError("Invalid session_id")
        
        data = response.json()
        email = data["email"]
        name = data["name"]
        picture = data.get("picture")
        
        # Check if user exists
        user = await self.db.users.find_one({"email": email}, {"_id": 0})
        
        if user:
            # Update user info if needed
            await self.db.users.update_one(
                {"email": email},
                {"$set": {"name": name, "picture": picture}}
            )
            user_id = user["user_id"]
        else:
            # Create new user
            user_id = f"user_{uuid.uuid4().hex[:12]}"
            user_doc = {
                "user_id": user_id,
                "email": email,
                "name": name,
                "picture": picture,
                "password_hash": None,  # OAuth user
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await self.db.users.insert_one(user_doc)
            
            # Create default subscription
            await self.create_default_subscription(user_id)
        
        # Create session
        session_token = await self.create_session(user_id)
        
        return {
            "user_id": user_id,
            "email": email,
            "name": name,
            "picture": picture,
            "session_token": session_token
        }
    
    async def create_default_subscription(self, user_id: str):
        """Create default free subscription for new user"""
        subscription_doc = {
            "user_id": user_id,
            "is_premium": False,
            "plan_type": None,
            "subscription_start": None,
            "subscription_end": None,
            "platform": "web",
            "payment_status": "none"
        }
        await self.db.subscriptions.insert_one(subscription_doc)
