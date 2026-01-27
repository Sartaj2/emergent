from fastapi import FastAPI, APIRouter, HTTPException, Query, Cookie, Response, Request
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
from enum import Enum
from auto_update_service import AutoUpdateScheduler
from auth_service import AuthService
from subscription_service import SubscriptionService
from auth_models import (
    RegisterRequest, LoginRequest, User, UserSession,
    SubscriptionStatusResponse, ActivateSubscriptionRequest
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize auto-update scheduler
auto_update_scheduler = AutoUpdateScheduler()

# Initialize auth and subscription services
auth_service = AuthService(db)
subscription_service = SubscriptionService(db)

# Enums
class RegionType(str, Enum):
    state = "state"
    country = "country"

class Importance(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"

# Models
class Region(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    type: RegionType

class RegionCreate(BaseModel):
    name: str
    type: RegionType

class Category(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str

class CategoryCreate(BaseModel):
    name: str

class CurrentAffair(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    short_description: str
    date: str  # YYYY-MM-DD format
    month: int
    year: int
    region_id: str
    region_name: str
    region_type: str
    category_id: str
    category_name: str
    importance: Importance
    source: Optional[str] = None
    created_at: str

class CurrentAffairCreate(BaseModel):
    title: str
    short_description: str
    date: str  # YYYY-MM-DD format
    month: int
    year: int
    region_id: str
    category_id: str
    importance: Importance
    source: Optional[str] = None

class CurrentAffairUpdate(BaseModel):
    title: Optional[str] = None
    short_description: Optional[str] = None
    date: Optional[str] = None
    month: Optional[int] = None
    year: Optional[int] = None
    region_id: Optional[str] = None
    category_id: Optional[str] = None
    importance: Optional[Importance] = None
    source: Optional[str] = None

# Authentication helper
async def get_current_user(
    request: Request,
    session_token: Optional[str] = Cookie(None),
    authorization: Optional[str] = None
) -> Optional[dict]:
    """Get current user from session_token cookie or Authorization header"""
    # REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    token = session_token
    
    # Fallback to Authorization header
    if not token and authorization:
        if authorization.startswith("Bearer "):
            token = authorization[7:]
    
    if not token:
        return None
    
    user = await auth_service.validate_session(token)
    return user

async def require_auth(request: Request, session_token: Optional[str] = Cookie(None)) -> dict:
    """Require authentication - raise 401 if not authenticated"""
    user = await get_current_user(request, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

async def require_premium(request: Request, session_token: Optional[str] = Cookie(None)) -> dict:
    """Require premium subscription"""
    user = await require_auth(request, session_token)
    is_premium = await subscription_service.is_premium(user["user_id"])
    if not is_premium:
        raise HTTPException(status_code=403, detail="Premium subscription required")
    return user

# Authentication endpoints
@api_router.post("/auth/register")
async def register(data: RegisterRequest):
    """Register new user with email/password"""
    try:
        user = await auth_service.create_user(data.email, data.password, data.name)
        session_token = await auth_service.create_session(user["user_id"])
        
        response = JSONResponse({
            "user": user,
            "message": "Registration successful"
        })
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=True,
            samesite="none",
            max_age=7*24*60*60,  # 7 days
            path="/"
        )
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/auth/login")
async def login(data: LoginRequest):
    """Login with email/password"""
    user = await auth_service.authenticate_user(data.email, data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    session_token = await auth_service.create_session(user["user_id"])
    
    response = JSONResponse({
        "user": user,
        "message": "Login successful"
    })
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        max_age=7*24*60*60,
        path="/"
    )
    return response

@api_router.get("/auth/session")
async def process_google_session(session_id: str):
    """Process Google OAuth session from Emergent Auth"""
    # REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    try:
        result = await auth_service.process_google_session(session_id)
        session_token = result["session_token"]
        
        response = JSONResponse({
            "user": {
                "user_id": result["user_id"],
                "email": result["email"],
                "name": result["name"],
                "picture": result["picture"]
            }
        })
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=True,
            samesite="none",
            max_age=7*24*60*60,
            path="/"
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/auth/me")
async def get_me(request: Request, session_token: Optional[str] = Cookie(None)):
    """Get current user info"""
    user = await get_current_user(request, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Get subscription status
    subscription = await subscription_service.get_subscription_status(user["user_id"])
    
    return {
        **user,
        "subscription": subscription
    }

@api_router.post("/auth/logout")
async def logout(session_token: Optional[str] = Cookie(None)):
    """Logout user"""
    if session_token:
        await auth_service.delete_session(session_token)
    
    response = JSONResponse({"message": "Logged out successfully"})
    response.delete_cookie(key="session_token", path="/")
    return response

# Subscription endpoints
@api_router.get("/subscription/status", response_model=SubscriptionStatusResponse)
async def get_subscription_status(request: Request, session_token: Optional[str] = Cookie(None)):
    """Get user's subscription status"""
    user = await require_auth(request, session_token)
    status = await subscription_service.get_subscription_status(user["user_id"])
    return status

@api_router.post("/subscription/activate")
async def activate_subscription(
    data: ActivateSubscriptionRequest,
    request: Request,
    session_token: Optional[str] = Cookie(None)
):
    """Activate premium subscription"""
    user = await require_auth(request, session_token)
    
    try:
        result = await subscription_service.activate_subscription(
            user["user_id"],
            data.plan_type,
            data.payment_token
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/subscription/cancel")
async def cancel_subscription(request: Request, session_token: Optional[str] = Cookie(None)):
    """Cancel premium subscription"""
    user = await require_auth(request, session_token)
    result = await subscription_service.cancel_subscription(user["user_id"])
    return result

@api_router.get("/subscription/pricing")
async def get_pricing():
    """Get subscription pricing"""
    return {
        "plans": [
            {
                "type": "monthly",
                "price": 49,
                "currency": "INR",
                "duration": "1 month",
                "features": [
                    "Ad-free experience",
                    "Access all months",
                    "Bookmark current affairs",
                    "Download monthly PDFs",
                    "Priority support"
                ]
            },
            {
                "type": "yearly",
                "price": 299,
                "currency": "INR",
                "duration": "12 months",
                "savings": "Save ₹289 (49%)",
                "features": [
                    "All monthly features",
                    "Best value for serious aspirants",
                    "Extended support",
                    "Early access to new features"
                ]
            }
        ]
    }

# Bookmarks endpoints (Premium only)
@api_router.post("/bookmarks/{affair_id}")
async def add_bookmark(affair_id: str, request: Request, session_token: Optional[str] = Cookie(None)):
    """Add bookmark (Premium only)"""
    user = await require_premium(request, session_token)
    
    # Check if already bookmarked
    existing = await db.bookmarks.find_one({
        "user_id": user["user_id"],
        "affair_id": affair_id
    }, {"_id": 0})
    
    if existing:
        return {"message": "Already bookmarked"}
    
    bookmark_doc = {
        "user_id": user["user_id"],
        "affair_id": affair_id,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.bookmarks.insert_one(bookmark_doc)
    
    return {"message": "Bookmark added"}

@api_router.delete("/bookmarks/{affair_id}")
async def remove_bookmark(affair_id: str, request: Request, session_token: Optional[str] = Cookie(None)):
    """Remove bookmark"""
    user = await require_auth(request, session_token)
    
    await db.bookmarks.delete_one({
        "user_id": user["user_id"],
        "affair_id": affair_id
    })
    
    return {"message": "Bookmark removed"}

@api_router.get("/bookmarks")
async def get_bookmarks(request: Request, session_token: Optional[str] = Cookie(None)):
    """Get user's bookmarked current affairs"""
    user = await require_premium(request, session_token)
    
    # Get bookmarks
    bookmarks = await db.bookmarks.find({"user_id": user["user_id"]}, {"_id": 0}).to_list(1000)
    
    # Get affair details for each bookmark
    affair_ids = [b["affair_id"] for b in bookmarks]
    affairs = await db.current_affairs.find({"id": {"$in": affair_ids}}, {"_id": 0}).to_list(1000)
    
    return affairs

# Regions endpoints
@api_router.get("/regions", response_model=List[Region])
async def get_regions():
    regions = await db.regions.find({}, {"_id": 0}).to_list(1000)
    return regions

@api_router.post("/regions", response_model=Region)
async def create_region(region: RegionCreate):
    # Check if region already exists
    existing = await db.regions.find_one({"name": region.name, "type": region.type}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Region already exists")
    
    region_id = region.name.lower().replace(" ", "_")
    doc = {
        "id": region_id,
        "name": region.name,
        "type": region.type
    }
    await db.regions.insert_one(doc)
    return Region(**doc)

# Categories endpoints
@api_router.get("/categories", response_model=List[Category])
async def get_categories():
    categories = await db.categories.find({}, {"_id": 0}).to_list(1000)
    return categories

@api_router.post("/categories", response_model=Category)
async def create_category(category: CategoryCreate):
    # Check if category already exists
    existing = await db.categories.find_one({"name": category.name}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    
    category_id = category.name.lower().replace(" ", "_").replace("&", "and")
    doc = {
        "id": category_id,
        "name": category.name
    }
    await db.categories.insert_one(doc)
    return Category(**doc)

# Current Affairs endpoints
@api_router.get("/current-affairs", response_model=List[CurrentAffair])
async def get_current_affairs(
    request: Request,
    month: Optional[int] = Query(None, ge=1, le=12),
    year: Optional[int] = Query(None),
    region_type: Optional[str] = Query(None),
    region_name: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    importance: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    session_token: Optional[str] = Cookie(None)
):
    # Check if user is premium
    user = await get_current_user(request, session_token)
    is_premium_user = False
    if user:
        is_premium_user = await subscription_service.is_premium(user["user_id"])
    
    query = {}
    
    if month:
        query["month"] = month
    if year:
        query["year"] = year
    if region_type:
        query["region_type"] = region_type
    if region_name:
        query["region_name"] = region_name
    if category:
        query["category_name"] = category
    if importance:
        query["importance"] = importance
    
    # Free users: restrict to last 2 months
    if not is_premium_user:
        current_date = datetime.now(timezone.utc)
        two_months_ago = current_date.replace(month=current_date.month - 2 if current_date.month > 2 else 12 + current_date.month - 2)
        
        # Build date filter for free users
        query["$or"] = [
            {"year": current_date.year, "month": {"$gte": two_months_ago.month}},
            {"year": current_date.year, "month": {"$lte": current_date.month}}
        ]
        
        # Handle year boundary
        if current_date.month <= 2:
            query["$or"].append({
                "year": current_date.year - 1,
                "month": {"$gte": two_months_ago.month}
            })
    
    # Sort by date descending (most recent first)
    affairs = await db.current_affairs.find(query, {"_id": 0}).sort("date", -1).limit(limit).to_list(limit)
    return affairs

@api_router.get("/current-affairs/{affair_id}", response_model=CurrentAffair)
async def get_current_affair(affair_id: str):
    affair = await db.current_affairs.find_one({"id": affair_id}, {"_id": 0})
    if not affair:
        raise HTTPException(status_code=404, detail="Current affair not found")
    return affair

@api_router.post("/current-affairs", response_model=CurrentAffair)
async def create_current_affair(affair: CurrentAffairCreate):
    # Fetch region and category details
    region = await db.regions.find_one({"id": affair.region_id}, {"_id": 0})
    if not region:
        raise HTTPException(status_code=400, detail="Region not found")
    
    category = await db.categories.find_one({"id": affair.category_id}, {"_id": 0})
    if not category:
        raise HTTPException(status_code=400, detail="Category not found")
    
    # Generate unique ID
    affair_id = f"{affair.year}_{affair.month}_{affair.title.lower().replace(' ', '_')[:30]}"
    
    doc = {
        "id": affair_id,
        "title": affair.title,
        "short_description": affair.short_description,
        "date": affair.date,
        "month": affair.month,
        "year": affair.year,
        "region_id": affair.region_id,
        "region_name": region["name"],
        "region_type": region["type"],
        "category_id": affair.category_id,
        "category_name": category["name"],
        "importance": affair.importance,
        "source": affair.source,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.current_affairs.insert_one(doc)
    return CurrentAffair(**doc)

@api_router.put("/current-affairs/{affair_id}", response_model=CurrentAffair)
async def update_current_affair(affair_id: str, update: CurrentAffairUpdate):
    # Check if affair exists
    existing = await db.current_affairs.find_one({"id": affair_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Current affair not found")
    
    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    
    # If region_id is being updated, fetch new region details
    if "region_id" in update_data:
        region = await db.regions.find_one({"id": update_data["region_id"]}, {"_id": 0})
        if not region:
            raise HTTPException(status_code=400, detail="Region not found")
        update_data["region_name"] = region["name"]
        update_data["region_type"] = region["type"]
    
    # If category_id is being updated, fetch new category details
    if "category_id" in update_data:
        category = await db.categories.find_one({"id": update_data["category_id"]}, {"_id": 0})
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
        update_data["category_name"] = category["name"]
    
    await db.current_affairs.update_one({"id": affair_id}, {"$set": update_data})
    
    updated_affair = await db.current_affairs.find_one({"id": affair_id}, {"_id": 0})
    return CurrentAffair(**updated_affair)

@api_router.delete("/current-affairs/{affair_id}")
async def delete_current_affair(affair_id: str):
    result = await db.current_affairs.delete_one({"id": affair_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Current affair not found")
    return {"message": "Current affair deleted successfully"}

# Initialize sample data
@api_router.post("/initialize-data")
async def initialize_sample_data():
    # Check if data already exists
    existing_count = await db.current_affairs.count_documents({})
    if existing_count > 0:
        return {"message": "Data already exists", "count": existing_count}
    
    # Create categories
    categories_data = [
        {"id": "polity", "name": "Polity"},
        {"id": "economy", "name": "Economy"},
        {"id": "environment", "name": "Environment"},
        {"id": "science_and_technology", "name": "Science & Technology"},
        {"id": "international_relations", "name": "International Relations"},
        {"id": "sports", "name": "Sports"},
        {"id": "culture", "name": "Culture"}
    ]
    await db.categories.insert_many(categories_data)
    
    # Create regions
    regions_data = [
        {"id": "india", "name": "India", "type": "country"},
        {"id": "rajasthan", "name": "Rajasthan", "type": "state"},
        {"id": "maharashtra", "name": "Maharashtra", "type": "state"},
        {"id": "karnataka", "name": "Karnataka", "type": "state"},
        {"id": "uttar_pradesh", "name": "Uttar Pradesh", "type": "state"},
        {"id": "global", "name": "Global", "type": "country"}
    ]
    await db.regions.insert_many(regions_data)
    
    # Create sample current affairs
    affairs_data = [
        {
            "id": "2025_1_budget_2025_announced",
            "title": "Union Budget 2025 Announced",
            "short_description": "The Finance Minister presented the Union Budget 2025 with key allocations for infrastructure, healthcare, and education. Major tax reforms announced for middle class.",
            "date": "2025-01-15",
            "month": 1,
            "year": 2025,
            "region_id": "india",
            "region_name": "India",
            "region_type": "country",
            "category_id": "economy",
            "category_name": "Economy",
            "importance": "High",
            "source": "PIB",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_1_rajasthan_solar_project",
            "title": "Rajasthan Launches Mega Solar Project",
            "short_description": "Rajasthan government inaugurated a 500 MW solar power plant in Jaisalmer district, aiming to increase renewable energy capacity.",
            "date": "2025-01-20",
            "month": 1,
            "year": 2025,
            "region_id": "rajasthan",
            "region_name": "Rajasthan",
            "region_type": "state",
            "category_id": "environment",
            "category_name": "Environment",
            "importance": "High",
            "source": "State Government",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_2_chandrayaan_4_mission",
            "title": "Chandrayaan-4 Mission Approved",
            "short_description": "ISRO's Chandrayaan-4 mission receives cabinet approval with budget allocation of Rs 2,500 crore. Mission aims to bring lunar samples back to Earth.",
            "date": "2025-02-10",
            "month": 2,
            "year": 2025,
            "region_id": "india",
            "region_name": "India",
            "region_type": "country",
            "category_id": "science_and_technology",
            "category_name": "Science & Technology",
            "importance": "High",
            "source": "ISRO",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_2_g20_summit_preparations",
            "title": "India Prepares for G20 Energy Summit",
            "short_description": "India to host G20 Energy Ministers meeting in Mumbai. Focus on clean energy transition and climate finance.",
            "date": "2025-02-15",
            "month": 2,
            "year": 2025,
            "region_id": "maharashtra",
            "region_name": "Maharashtra",
            "region_type": "state",
            "category_id": "international_relations",
            "category_name": "International Relations",
            "importance": "Medium",
            "source": "MEA",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_3_cricket_world_cup_hosting",
            "title": "India to Host ICC Champions Trophy 2025",
            "short_description": "BCCI confirms venues for ICC Champions Trophy with matches scheduled across major cities including Bangalore and Mumbai.",
            "date": "2025-03-05",
            "month": 3,
            "year": 2025,
            "region_id": "india",
            "region_name": "India",
            "region_type": "country",
            "category_id": "sports",
            "category_name": "Sports",
            "importance": "Medium",
            "source": "BCCI",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_3_up_expressway_inauguration",
            "title": "Ganga Expressway Phase 1 Inaugurated",
            "short_description": "Uttar Pradesh CM inaugurates first phase of Ganga Expressway connecting Meerut to Prayagraj, reducing travel time significantly.",
            "date": "2025-03-12",
            "month": 3,
            "year": 2025,
            "region_id": "uttar_pradesh",
            "region_name": "Uttar Pradesh",
            "region_type": "state",
            "category_id": "economy",
            "category_name": "Economy",
            "importance": "High",
            "source": "State Government",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_1_ram_mandir_tourism",
            "title": "Ayodhya Records Record Tourist Footfall",
            "short_description": "Ayodhya witnesses unprecedented tourist influx post Ram Mandir consecration, boosting local economy and cultural tourism.",
            "date": "2025-01-25",
            "month": 1,
            "year": 2025,
            "region_id": "uttar_pradesh",
            "region_name": "Uttar Pradesh",
            "region_type": "state",
            "category_id": "culture",
            "category_name": "Culture",
            "importance": "Medium",
            "source": "Tourism Department",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_2_karnataka_ev_policy",
            "title": "Karnataka Announces EV Manufacturing Hub",
            "short_description": "Karnataka government unveils policy to establish state as India's EV manufacturing hub with incentives for battery production units.",
            "date": "2025-02-20",
            "month": 2,
            "year": 2025,
            "region_id": "karnataka",
            "region_name": "Karnataka",
            "region_type": "state",
            "category_id": "economy",
            "category_name": "Economy",
            "importance": "High",
            "source": "State Government",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_3_ai_regulation_bill",
            "title": "India Proposes AI Regulation Framework",
            "short_description": "Government introduces Digital India AI Regulation Bill 2025 focusing on ethical AI development and data privacy standards.",
            "date": "2025-03-18",
            "month": 3,
            "year": 2025,
            "region_id": "india",
            "region_name": "India",
            "region_type": "country",
            "category_id": "polity",
            "category_name": "Polity",
            "importance": "High",
            "source": "Parliament",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_1_global_climate_summit",
            "title": "Global Climate Summit 2025 Outcomes",
            "short_description": "World leaders agree on enhanced climate commitments at Davos with focus on carbon neutrality by 2050.",
            "date": "2025-01-28",
            "month": 1,
            "year": 2025,
            "region_id": "global",
            "region_name": "Global",
            "region_type": "country",
            "category_id": "environment",
            "category_name": "Environment",
            "importance": "High",
            "source": "WEF",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_2_rajasthan_heritage_festival",
            "title": "Rajasthan Heritage Festival 2025",
            "short_description": "Annual Rajasthan Heritage Festival kicks off in Jaipur showcasing traditional arts, crafts, and folk performances.",
            "date": "2025-02-25",
            "month": 2,
            "year": 2025,
            "region_id": "rajasthan",
            "region_name": "Rajasthan",
            "region_type": "state",
            "category_id": "culture",
            "category_name": "Culture",
            "importance": "Low",
            "source": "Tourism Department",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": "2025_3_quantum_computing_breakthrough",
            "title": "Indian Scientists Achieve Quantum Computing Milestone",
            "short_description": "IISc Bangalore researchers develop indigenous quantum processor with 25 qubits, marking significant advancement in quantum technology.",
            "date": "2025-03-22",
            "month": 3,
            "year": 2025,
            "region_id": "karnataka",
            "region_name": "Karnataka",
            "region_type": "state",
            "category_id": "science_and_technology",
            "category_name": "Science & Technology",
            "importance": "Medium",
            "source": "IISc",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    await db.current_affairs.insert_many(affairs_data)
    
    return {
        "message": "Sample data initialized successfully",
        "categories_count": len(categories_data),
        "regions_count": len(regions_data),
        "affairs_count": len(affairs_data)
    }

# Add comprehensive current affairs data
@api_router.post("/seed-comprehensive-data")
async def seed_comprehensive_data():
    try:
        from seed_data import current_affairs_data
        
        # Get all existing affair IDs
        existing_affairs = await db.current_affairs.find({}, {"_id": 0, "id": 1}).to_list(1000)
        existing_ids = {affair["id"] for affair in existing_affairs}
        
        # Filter out duplicates
        new_affairs = [affair for affair in current_affairs_data if affair["id"] not in existing_ids]
        
        if not new_affairs:
            return {"message": "All current affairs already exist", "count": 0}
        
        # Add created_at timestamp to all new affairs
        for affair in new_affairs:
            affair["created_at"] = datetime.now(timezone.utc).isoformat()
            # Fetch region and category names
            region = await db.regions.find_one({"id": affair["region_id"]}, {"_id": 0})
            category = await db.categories.find_one({"id": affair["category_id"]}, {"_id": 0})
            
            if region and category:
                affair["region_name"] = region["name"]
                affair["region_type"] = region["type"]
                affair["category_name"] = category["name"]
        
        # Insert new affairs
        if new_affairs:
            await db.current_affairs.insert_many(new_affairs)
        
        return {
            "message": "Comprehensive data seeded successfully",
            "new_affairs_added": len(new_affairs),
            "total_affairs": len(current_affairs_data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error seeding data: {str(e)}")

# Auto-update endpoints
@api_router.post("/auto-update/trigger")
async def trigger_auto_update():
    """Manually trigger current affairs auto-update"""
    try:
        result = await auto_update_scheduler.run_now()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Auto-update failed: {str(e)}")

@api_router.get("/auto-update/status")
async def get_auto_update_status():
    """Get auto-update scheduler status"""
    is_running = auto_update_scheduler.scheduler.running if auto_update_scheduler.scheduler else False
    return {
        "status": "active" if is_running else "stopped",
        "next_run": "Daily at 6:00 AM IST" if is_running else "Disabled",
        "description": "Fetches 3-5 current affairs daily from FREE RSS feeds (PIB, The Hindu)",
        "cost": "Minimal AI tokens (~1000 tokens/day)"
    }

@api_router.post("/auto-update/start")
async def start_auto_update():
    """Start the auto-update scheduler"""
    try:
        if not auto_update_scheduler.scheduler or not auto_update_scheduler.scheduler.running:
            auto_update_scheduler.start()
            return {
                "status": "success",
                "message": "Auto-update scheduler started successfully",
                "next_run": "Daily at 6:00 AM IST"
            }
        else:
            return {
                "status": "info",
                "message": "Auto-update scheduler is already running"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start scheduler: {str(e)}")

@api_router.post("/auto-update/stop")
async def stop_auto_update():
    """Stop the auto-update scheduler"""
    try:
        if auto_update_scheduler.scheduler and auto_update_scheduler.scheduler.running:
            auto_update_scheduler.stop()
            return {
                "status": "success",
                "message": "Auto-update scheduler stopped successfully"
            }
        else:
            return {
                "status": "info",
                "message": "Auto-update scheduler is already stopped"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop scheduler: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    """Initialize and start auto-update scheduler on startup"""
    try:
        # Initialize auto-update service
        api_key = os.environ.get('EMERGENT_LLM_KEY', '')
        if api_key:
            await auto_update_scheduler.initialize(
                mongo_url=os.environ['MONGO_URL'],
                db_name=os.environ['DB_NAME'],
                api_key=api_key
            )
            auto_update_scheduler.start()
            logger.info("✓ Auto-update scheduler started successfully")
        else:
            logger.warning("⚠ EMERGENT_LLM_KEY not found - auto-update disabled")
    except Exception as e:
        logger.error(f"✗ Failed to start auto-update scheduler: {str(e)}")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
    auto_update_scheduler.stop()
    logger.info("✓ Server shutdown complete")